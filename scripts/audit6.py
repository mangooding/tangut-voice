"""Frozen evidence audit. Never constructs missing segment strings."""
import argparse
import csv
import gzip
import io
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.evidence import INPUTS, WestRows, read_input, FIELDS
from scripts.loci import CHECKSUMS, verify, SOURCE
from scripts.nishida6 import INPUT

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/"reports"
COLUMNS = {"kychanov":"克","nishida":"西","sofronov":"索","li_fanwen":"李栏","miyake":"三宅栏"}


def check(value,detail):
    if not value:
        raise ValueError(detail)


def rows(file):
    return list(csv.DictReader(io.StringIO((REPORT/file).read_text(encoding="utf8")),delimiter="\t"))


def index(name,fetch):
    js = verify(name,fetch).decode("utf8")
    found = re.findall(r'L2008\[(\d+)\]\s*=\s*(\[[^\n;]+\])\s*;',js)
    return {int(k):json.loads(v) for k,v in found}


def run(fetch=False):
    payload = (ROOT/"private/txg-readings.json.gz").read_bytes()
    check(sha256(payload).hexdigest()==INPUT,"revision cache")
    data = json.loads(gzip.decompress(payload))
    table = data["systems"]
    earlier = json.loads((REPORT/"recheck.json").read_bytes())["supplementary_review"]
    queue = rows("silent-fifth.tsv")
    old = {(r["code"],r["system"]):r for r in rows("secondary-sources.tsv")}
    heads = {}
    for r in sorted(queue,key=lambda x:"其他" not in x["原分组"]):
        code,ch = r["code"],r["字"]
        check(code==f"U+{ord(ch):05X}" and code not in heads,code)
        hits = {}
        for system,label in COLUMNS.items():
            value = table[system].get(ch,"")
            shown = value
            if system=="miyake" and value!=r[label] and value and value[-1] in "01234":
                shown = "⁰¹²³⁴"[int(value[-1])]+value[:-1]
            check(shown==r[label],(code,system,shown,r[label]))
            if value and label in "克西索":
                row = old[code,system]
                check(row["字"]==ch and value==row["raw"] and int(row["oldid"])==data["revisions"][system]
                      and int(row["question_mark"])==int("?" in value),row)
                hits[system] = value
        if hits:
            check(earlier[code]["forms"]==hits,code)
        heads[code] = dict(forms=hits,lookup=[],rhyme_matches=0,code_conflicts=0,complete_fan=0,manuscript=[],palm=[])
    check(len(heads)==154 and sum(bool(x["forms"]) for x in heads.values())==19
          and sum(len(x["forms"]) for x in heads.values())==22,"unexpected revision scope")

    ty,wh = (index(n,fetch) for n in ("ty.js","wh.js"))
    for i in sorted(set(ty)|set(wh)):
        a,b = ty.get(i),wh.get(i)
        if a and b:
            check(a[0]==b[0],i)
        low = (a or b)[0]
        if not re.fullmatch(r"[a-fA-F0-9]{4}",low):
            continue
        code = "U+1"+low.upper()
        if code in heads:
            heads[code]["lookup"].append([i,*(a[1:3] if a else ["",""]),b[1] if b else ""])
    def hit(ch):
        return heads.get(f"U+{ord(ch):05X}") if len(ch)==1 else None

    # Count only. No bulk redistribution of restricted table contents.
    for row in list(csv.reader(io.StringIO(read_input("rhyme",fetch))))[1:]:
        item = hit(row[1])
        if item:
            if row[2]!=f"U+{ord(row[1]):05X}":
                item["code_conflicts"] += 1
                continue
            item["rhyme_matches"] += 1
            if hit_tangut(row[27]) and hit_tangut(row[28]):
                item["complete_fan"] += 1
    for key in ("1842","3909","3911"):
        for row in WestRows(read_input(key,fetch)).rows:
            col = 2 if key=="1842" else 1
            if len(row)>col and (item:=hit(row[col])):
                item["manuscript"].append([key,row[0]])
    for row in csv.DictReader(io.StringIO(read_input("early10",fetch)),delimiter="\t"):
        if item:=hit(row["字"]):
            item["palm"] = [k for k in FIELDS if row["珠"+k]]
    sources = {k:[v[1],v[2]] for k,v in INPUTS.items()}
    sources.update({name:[SOURCE[name],CHECKSUMS[name]] for name in ("ty.js","wh.js")})
    totals = {}
    for group in sorted(set(r["原分组"] for r in queue)):
        seq = [heads[r["code"]] for r in queue if r["原分组"]==group]
        totals[group] = dict(count=len(seq),**{k:sum(bool(r[k]) for r in seq) for k in seq[0]},
                             located=sum(any(any(t[1:]) for t in r["lookup"]) for r in seq))
    return dict(sources=sources,extract_sha256=INPUT,revisions=data["revisions"],totals=totals,heads=heads)


def hit_tangut(s):
    return len(s)==1 and (0x17000<=ord(s)<=0x187ff or 0x18d00<=ord(s)<=0x18dff)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch",action="store_true")
    result = run(parser.parse_args().fetch)
    (REPORT/"audit6.json").write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode())
    print(result["totals"])
