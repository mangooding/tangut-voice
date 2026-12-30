"""Reproducible edition overlay. No edits to frozen earlier inputs."""
import csv
import io
import json
from hashlib import sha256
from pathlib import Path

if __package__:
    from .fourth import load, ROOT, require, rows
else:
    from fourth import load, ROOT, require, rows

READINGS = {"U+17D36": "ɔ", "U+18403": "ɑ"}
LOCUS = "U+170D0"
INPUTS = ["scripts/fifth.py","reports/fourth.json","reports/silent-fourth.tsv",
          "reports/breathy.json","reports/onset5.json","reports/loci.tsv","reports/miyake5.tsv",
          "reports/recheck.json","reports/recovery.json"]


def fingerprint(name):
    return sha256((ROOT/name).read_bytes()).hexdigest()


def review():
    fourth=load("reports/fourth.json")
    candidates=load("reports/recheck.json")["supplementary_review"]
    report=load("reports/breathy.json")
    require(report["eligible"] and all(x["passed"] for x in report["groups"].values()),"tail checks")
    for entries in (report["setup"]["source_sha256"],load("reports/onset5.json")["hashes"]):
        for k,h in entries.items():
            require(fingerprint(k)==h,k)
    grades=rows("primary-followup.tsv")
    miyake={r["code"]:r for r in rows("miyake5.tsv")}
    for r in grades:
        entry=miyake[r["code"]]
        require(entry["tone"]==r["superscript"].translate(str.maketrans("⁰¹²⁴","0124")),r["code"])
    loci={}
    for item in rows("loci.tsv"):
        loci.setdefault(item["code"],[]).append(item)
    require(len(loci)==8 and set(loci)<=set(fourth["silent"]), "locator set")
    ctx=report["context"]
    require(not ctx["issues"] and ctx["ipa"].replace("ˈ","")==ctx["target"]=="dʒɨw"
            and LOCUS in loci,"Miyake 2011")
    queue=rows("silent-fourth.tsv")
    require([r["code"] for r in queue]==fourth["silent"],"frozen queue")
    changes={}
    kept=[]
    for row in queue:
        k=row["code"]
        if k not in READINGS:
            if k==LOCUS:
                row["说明"]="三宅 2011 年仅就腰义提出拟读，另一义及后版音段仍待核。"
            if k in loci:
                row["说明"]+=" 参见原书定位表。"
            if k=="U+17B70":
                row["说明"]+=" 另有同号异字风险，不能据字典号借读。"
            kept.append(row)
            continue
        vowel=READINGS[k]
        case=report["groups"]["l"]["items"][vowel]
        engine=case["base_engine"]
        form="l"+vowel+"ɦ"
        require(row["西"]==form==candidates[k]["forms"]["nishida"],k)
        require(engine["target"]==engine["ipa"].replace("ˈ","")==form[:-1],k)
        require(case["passed"] and not case["files"]["mixed"]["issues"],k)
        changes[k]=dict(ref=row["来源索引"],reading=["nishida",form,engine["voice"]+":"+engine["ph"]+" + tail-v1",79050798],
            source="https://en.wiktionary.org/w/index.php?oldid=79050798",
            reason="据西田栏独立试读。前段引擎回显 "+engine["ipa"]+"，末段另做有声气息过渡。不能据此确定历史韵尾。",
            sha256=case["files"]["mixed"]["sha256"])
    require(set(changes)==set(READINGS),"missing release")
    out=io.StringIO()
    writer=csv.DictWriter(out, list(kept[0]), delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(kept)
    text=out.getvalue()
    hashes={k:fingerprint(k) for k in INPUTS}
    hashes["reports/silent-fifth.tsv"]=sha256(text.encode()).hexdigest()
    return dict(hashes=hashes,playable=fourth["playable"]+len(changes),new=changes,
                silent=[r["code"] for r in kept],loci=list(loci),context={LOCUS:ctx["sha256"]}),text


def apply(bank,verified,prior_count):
    report=load("reports/fifth.json")
    for k,h in report["hashes"].items():
        require(fingerprint(k)==h,k)
    tests=load("reports/breathy.json")
    require(tests["eligible"] and prior_count+len(report["new"])==report["playable"],"coverage")
    bank["tail"]={}
    for code,record in report["new"].items():
        case=tests["groups"]["l"]["items"][READINGS[code]]
        files=case["files"]
        key=record["reading"][2]
        require(not any(bank["routes"][code]) and code not in bank["other"] and
                key not in bank["clips"] and files["mixed"]["sha256"]==record["sha256"],code)
        m=files["mixed"]["metrics"]
        indices=[verified(files[mode]) for mode in ("base","mixed","air")]
        bank["clips"][key]=[indices[1],case["base_engine"]["ipa"],m["ms"],m["start_hz"],m["end_hz"]]
        bank["other"][code]=record["reading"]
        bank["pending"].pop(code,None)
        bank["trail"][code].update(record)
        bank["tail"][code]=dict(sounds=indices,periodicity=[round(files[k]["tail"]["periodicity"],3)
                                                          for k in ("base","mixed","air")])
    ctx=tests["context"]
    require(ctx["sha256"]==report["context"][LOCUS],"Miyake context")
    bank["context"][LOCUS]=dict(title="《同音》乙本 · 仅限“腰”义",
        search="腰 驼背 1885 ¹dʒɨw",doc="loci",paired=False,
        lines=[["三宅 2011　¹dʒɨw","http://amritas.com/110827.htm#08262359","原文（HTTP）"]],
        tracks=[["腰义假说 · 135 Hz",[verified(ctx)]]],
        note="限乙本 38A65。另一义“驼背”读法未定。后版仍有缺文，不计单字补音。")
    for row in rows("silent-fifth.tsv"):
        bank["trail"][row["code"]]["reason"]=row["说明"]
    bank["loci"]={}
    for item in rows("loci.tsv"):
        bank["loci"].setdefault(item["code"],[]).append(
            [item[k] for k in ("source","locator","status","note","url")])
    bank["tone4"]={r["code"]:r["tone"] for r in rows("miyake5.tsv") if r["code"] in bank["ungraded"]}
    onset=load("reports/onset5.json")
    by_sha={tuple(i["sha256"] for i in row["items"]):row for row in onset["pairs"].values()}
    for pair in bank["abx"]:
        if pair["family"]=="ng":
            result=by_sha[tuple(pair["window"]["hashes"])]
            pair["spectra"]=[result[k]["state"] for k in ("early","late")]
    return report["playable"]


if __name__=="__main__":
    report,text=review()
    (ROOT/"reports/silent-fifth.tsv").write_bytes(text.encode())
    (ROOT/"reports/fifth.json").write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode())
    print(report["playable"],len(report["silent"]),len(report["loci"]))
