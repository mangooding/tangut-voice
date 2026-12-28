"""Recheck three Wiktionary editions against the frozen third-round queue."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private"
OUT = ROOT / "reports"
MODULES = ("LFW2008","Miyake","Kychanov2006","Sofronov1968","Nishida1966")
REVISIONS = {
    "en": (79050796,79050797,79050795,79050799,79050798),
    "ja": (1875278,1875279,1875280,1875281,1875282),
    "zh": (7647192,7647196,7647197,7647212,7647213),
}
# The original edition-level page queries included both existing and missing titles.
# Pin the positive results, not the time-varying status of missing pages.
PAGES = {
    "en": (66524376,66524411,92349541,83302022,89633003,83303292,83304165,
           89610251,66527398,66527538,66527740,66530615,83306581,83306819,
           66530866,83306839,83306943,66539045,66539866,89524610,89524827,
           89525076,89526081,89532261,89537896,89547540,93476179,89547735,
           89547769,89552290,89564754,93521417),
    "ja": (2098312,2139268,2139294),
    "zh": (7655967,),
}
SUP = dict(zip("⁰¹²³⁴","01234"))
SUB = dict(zip("₁₂₃₄","1234"))
UNKNOWN = "<sub>?</sub>"


def revisions(lang, name, ids, fetch):
    files = [PRIVATE/f"followup-{lang}-{k}.json" for k in
             (("tables",) if name=="tables" else (0,45,90))]
    saved = PRIVATE/f"followup-{lang}-pinned-{name}.json"
    if not all(file.exists() for file in files):
        if not saved.exists():
            if not fetch:
                raise FileNotFoundError("Missing source. Re-run with --fetch.")
            query = urlencode(dict(action="query",format="json",formatversion=2,
                prop="revisions",rvprop="ids|timestamp|content",rvslots="main",
                revids="|".join(map(str,ids))))
            req = Request(f"https://{lang}.wiktionary.org/w/api.php?"+query,
                headers={"User-Agent":"TangutVoiceResearch/0.1 (https://github.com/mangooding/tangut-voice)"})
            PRIVATE.mkdir(exist_ok=True)
            with urlopen(req, timeout=40) as response:
                body=response.read()
            if "query" not in json.loads(body):
                raise ValueError("Wiktionary query failed")
            saved.write_bytes(body)
            time.sleep(1)
        files=[saved]
    found={}
    for file in files:
        for page in json.loads(file.read_bytes())["query"]["pages"]:
            for rev in page.get("revisions",[]):
                found[rev["revid"]]=(page["title"], rev["slots"]["main"]["content"])
    if set(found)!=set(ids):
        raise ValueError(f"Unexpected revisions in {lang} {name}")
    return found


def sha(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()


def main(fetch=False):
    catalog=json.loads((ROOT/"data/open-readings.json").read_bytes())["records"]
    targets=[code for code in json.loads((OUT/"recovery.json").read_bytes())["silent"]
             if int(code[2:],16)<0x187ED]
    src={}
    titles={}
    for lang,ids in REVISIONS.items():
        sources=revisions(lang,"tables",ids,fetch)
        src[lang]={}
        for name,rev in zip(MODULES,ids):
            title,raw=sources[rev]
            if not title.endswith("/"+name):
                raise ValueError((lang,name,title))
            src[lang][name]=raw
        titles[lang]=revisions(lang,"pages",PAGES[lang],fetch)
    if not src["en"]==src["ja"]==src["zh"]:
        raise ValueError("New edition mismatch")
    page_refs={}
    for lang,entries in titles.items():
        for rev,(char,body) in entries.items():
            code=f"U+{ord(char):05X}"
            if code not in targets:
                raise ValueError("Unexpected page title")
            if "{{txg-pron}}" in body:
                state="template"
            elif "Not known." in body or "未知" in body:
                state="explicit_unknown"
            else:
                raise ValueError((lang,rev))
            locators={k:v for k,v in re.findall(r'\|(wh|tya|tyb)=([A-Z0-9.]+)',body)}
            page_refs.setdefault(code,{})[lang]=dict(revision=rev,sha256=sha(body),
                state=state,locators=locators)
    raw_map={}
    for line in src["en"]["Miyake"].splitlines():
        parts=line.split('"')
        if len(parts)==5:
            char,raw=parts[1],parts[3]
            code=f"U+{ord(char):05X}"
            if code in raw_map:
                raise ValueError(code)
            raw_map[code]=raw
    if set(raw_map)!={k for k,v in catalog.items() if v[1]}:
        raise ValueError("Module and open column keys differ")
    buf=io.StringIO()
    w=csv.writer(buf,delimiter="\t",lineterminator="\n")
    w.writerow(["code","char","raw","superscript","grade_status","segment","segment_status","flattened","oldid"])
    positions=Counter()
    states=Counter()
    for code,raw in sorted(raw_map.items()):
        plain=catalog[code][1]
        if raw.endswith(UNKNOWN):
            stem=raw[1:-len(UNKNOWN)]
            if raw[1:]+SUP[raw[0]]!=plain:
                raise ValueError(code)
            positions[raw[0]]+=1
            state="incomplete" if "?" in stem else "unmarked"
            states[state]+=1
            w.writerow([code,chr(int(code[2:],16)),raw,raw[0],"unknown",stem,state,plain,REVISIONS["en"][1]])
        elif raw[1:-1]+SUB[raw[-1]]!=plain:
            raise ValueError((code,raw,plain))
    if sum(positions.values())!=93:
        raise ValueError("Check module shape")
    summary=dict(target_count=len(targets),target_codes=targets,
        api="https://{lang}.wiktionary.org/w/api.php",
        modules={name:dict(sha256=sha(txt),oldids={lang:ids[MODULES.index(name)]
            for lang,ids in REVISIONS.items()}) for name,txt in src["en"].items()},
        raw_miyake_count=len(raw_map),unknown_grade_superscripts=positions,
        unknown_grade_segment_states=states,unknown_grade_in_queue=sum(
            raw_map.get(k,"").endswith(UNKNOWN) for k in targets),
        pages={k:page_refs[k] for k in sorted(page_refs)})
    (OUT/"primary-followup.tsv").write_bytes(buf.getvalue().encode("utf8"))
    (OUT/"primary-followup.json").write_bytes((json.dumps(summary,indent=2,
        ensure_ascii=False,sort_keys=True)+"\n").encode("utf8"))
    print(len(raw_map),positions,states,len(targets),summary["unknown_grade_in_queue"],len(page_refs))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--fetch",action="store_true")
    main(parser.parse_args().fetch)
