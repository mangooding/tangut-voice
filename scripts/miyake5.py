"""Audit selected rows in Miyake 4.0 without exporting the workbook.

Run with xlrd 2.0.2. See docs/miyake5.md for source/version caveats.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT/'reports'
PRIVATE = ROOT/'private'
INPUTS = {
    "miyake5-4.xls": ("http://amritas.com/Tangut/tangutdb-4-0.xls",
                      "d939746e94d6160028c43530bc6aa4bc86afbba769564672d9c8f4e48f8787c6"),
    "miyake5-131.xls": ("http://www.amritas.com/Tangut/tangutdb-1-3-1.xls",
                        "d969ffa1956d52a1d89d94469507aaf0e7c85a1da45b6257246e31c5ff5bd1f7"),
}
HEAD = "code char status row4 lfw version initial_class rhyme tone subrhyme grade part version_check source".split()


def check(test, field):
    if not test:
        raise ValueError(field)


def get(path, url, expected, fetch):
    new = not path.exists()
    if new:
        if not fetch:
            raise FileNotFoundError(f"Missing {path.name}. See docs/miyake5.md or use --fetch.")
        with urlopen(url, timeout=45) as response:
            raw = response.read()
    else:
        raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, path.name)
    if new:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)
    return raw


def workbook(raw):
    import xlrd
    check(xlrd.__version__ == '2.0.2', "Use xlrd==2.0.2")
    # XLS SST continuation records can cut a UTF-16 surrogate pair in two.
    # Preserve the halves temporarily, then require strict full-cell decoding.
    original = xlrd.book.unicode
    try:
        xlrd.book.unicode = lambda b, enc: b.decode(enc, "surrogatepass")
        return xlrd.open_workbook(file_contents=raw)
    finally:
        xlrd.book.unicode = original


def text(v):
    if isinstance(v, str):
        return v.encode("utf-16-le", "surrogatepass").decode("utf-16-le")
    return str(int(v)) if isinstance(v, float) and v.is_integer() else str(v)


def table(sheet):
    for idx in range(1, sheet.nrows):
        yield idx + 1, [text(v) for v in sheet.row_values(idx)]


def records(name):
    with (REPORTS/name).open(encoding="utf-8", newline="") as src:
        return {r["code"]:r for r in csv.DictReader(src, delimiter="\t")}


def compare(fetch=False):
    u, h = json.loads((REPORTS/'recovery.json').read_bytes())["inputs"]["TangutSources-18.txt"]
    src = get(PRIVATE/'TangutSources-18.txt',u,h,fetch).decode("utf8")
    ids = {line.split("\t")[0]:line.split("\t")[2] for line in src.splitlines()
           if line.startswith("U+") and "\tkTGT_MergedSrc\t" in line}
    modern, old = [workbook(get(PRIVATE/k, u, h, fetch)) for k,(u,h) in INPUTS.items()]
    m = modern.sheet_by_name("database")
    check(m.row_values(0)[1:11] == ["Tangraph","Unicode","LFW2008","LFW1997","Simple",
          "Complex","Class","Rhyme","Tone","Subrhyme"],"4.0 columns")
    check(m.cell_value(0,17)=="Grade" and old.sheet_by_index(0).cell_value(0,2)=="Complex","fields")
    index = defaultdict(list)
    sources = defaultdict(list)
    for i, r in table(m):
        check(f"U+{ord(r[1]):X}" == r[2], f"code and glyph differ at row {i}")
        index[r[2]].append((i,r))
        for n,year in ((3,"2008"),(4,"1997")):
            if r[n] != "-":
                sources[f"L{year}-{r[n][1:]}"].append((i,r))
    check(m.nrows==6087 and len(index)==6064,"4.0 keys")
    older = defaultdict(list)
    for i, r in table(old.sheet_by_index(0)):
        older[r[0]].append(r[2])
    changes = [r[2] for i,r in table(modern.sheet_by_name("changelog"))]
    check("L4541: add tone 1" in changes and "L3007: add B variant" in changes,"changelog")
    gaps = records("silent-fourth.tsv")
    unknown = records("primary-followup.tsv")
    check(len(gaps)==156 and len(unknown)==93,"inputs")
    results = {}
    for code in sorted(gaps.keys() | unknown.keys()):
        ref = ids[code]
        if code in gaps:
            check(ref==gaps[code]["来源索引"],code)
        d = dict(code=code, char=chr(int(code[2:],16)), source=ref)
        results[code]=d
        matches=index.get(code,[])
        if not matches:
            if sources.get(ref):
                check(code=="U+17B70" and [r[2] for i,r in sources[ref]]==["U+17A93"],code)
                d.update(status="id_conflict",version_check="different_code")
            else:
                d.update(status="other_edition" if ref.startswith("L") else "absent")
            continue
        check(len(matches)==1 and sources[ref]==matches, code)
        i,r=matches[0]
        lfw=r[3] if ref.startswith("L2008-") else r[4]
        tone=r[9] if r[9]!="?" else ""
        grade=r[17] if r[17]!="?" else ""
        if code in gaps:
            check("?" in r[5] and "?" in r[6],code)
        if code in unknown:
            t=unknown[code]
            check(not grade and "⁰¹²³⁴"[int(tone)]==t["superscript"] and
                  r[6]==tone+t["segment"]+"?", code)
        if r[3]=="-":
            comparison="1997_only"
        elif r[3] in ("L3007A","L3007B"):
            check(older["L3007"]==[r[6]] and not older.get(r[3]), code)
            comparison="unsplit_3007"
        else:
            check(len(older[r[3]])==1, code)
            comparison="same_complex"
            if older[r[3]]!=[r[6]]:
                check(r[3]=="L4541" and older[r[3]]==["0a?"] and r[6]=="1a?",code)
                comparison="tone_0_to_1"
        part=("both_missing" if r[5] in ("?","??") else "initial_missing" if r[5].startswith("?")
              else "final_missing" if r[5].endswith("?") else "vowel_missing" if "?" in r[5]
              else "grade_only_missing")
        if code in unknown:
            check((part=="grade_only_missing")==(unknown[code]["segment_status"]=="unmarked"), code)
        d.update(status="matched",row4=i,lfw=lfw,version=ref[1:5],initial_class=r[7],
                 rhyme=r[8].strip("?"),tone=tone,subrhyme=r[10].strip("?"),grade=grade,
                 part=part,version_check=comparison)
    check(Counter(results[k].get("tone") for k in unknown)=={"0":86,"1":2,"2":4,"4":1},"tones")
    check(sum(results[k]["status"]=="matched" for k in gaps)==70,"gap coverage")
    return list(results.values())


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fetch",action="store_true")
    result=compare(ap.parse_args().fetch)
    out=io.StringIO()
    w=csv.DictWriter(out, fieldnames=HEAD,delimiter="\t",lineterminator="\n")
    w.writeheader()
    w.writerows(result)
    (REPORTS/"miyake5.tsv").write_bytes(out.getvalue().encode())
    for name in ("status","version_check","part"):
        print(name,Counter(r.get(name) for r in result))


if __name__=="__main__":
    main()
