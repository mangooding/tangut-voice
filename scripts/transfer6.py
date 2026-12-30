"""Transfer to held-out voices and vowels, including mismatched places."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import onset5 as o
from scripts.six_audio import ROOT, DIR, initialize, probe, write_json


def axes():
    train = o.load("six-audio")["onsets"]["samples"]
    raw,residual = [],[]
    for samples in train.values():
        ng,nd,mb = [o.difference([o.read_sample(x,True) for x in samples[key]],10)
                     for key in ("ng","nd","mb")]
        raw.append(ng)
        residual.append(ng-(nd+mb)/2)
    return {"base":np.mean(raw,axis=0),"residual":np.mean(residual,axis=0)}


def evaluate(items,reference):
    groups = ("Ng","nd","mb","ng","mg","Nd","Nb")
    tests = {}
    waves = {k:o.read_sample(v,True) for k,v in items.items() if not v["issues"]}
    for name,axis in reference.items():
        tests[name] = {a+b:o.evaluate((waves[a],waves[b]),"early",axis) if a in waves and b in waves
                       else dict(state="abstain") for a,b in groups}
    return tests


def run():
    DIR.mkdir(parents=True,exist_ok=True)
    reference = axes()
    setup = initialize()
    for p in ("scripts/six_audio.py","scripts/transfer6.py","scripts/onset5.py","scripts/windows_abx.py",
              "reports/six-audio.json","docs/transfer6-plan.md"):
        setup["source_sha256"][p] = o.digest(p)
    sets = {}
    for voice in ("it","da","pt"):
        for v in "eoə":
            items = {}
            for c in "Ngndmb":
                ph = c+"'"+v.replace("ə","@")
                target = {"N":"ŋ","g":"ɡ"}.get(c,c)+v
                _,items[c] = probe(voice,ph,target)
            sets[voice+":"+v] = dict(items=items,tests=evaluate(items,reference))
    counts = {name:{pair:dict(Counter(x["tests"][name][pair]["state"] for x in sets.values()))
                    for pair in next(iter(sets.values()))["tests"][name]} for name in reference}
    tally = counts["residual"]
    first = tally["Ng"]=={"forward":9} and all(not ({"forward","abstain"} & set(tally[k])) for k in ("nd","mb"))
    cross = sum(tally[k].get("forward",0) for k in ("ng","mg","Nd","Nb"))
    missed = sum(tally[k].get("abstain",0) for k in ("ng","mg","Nd","Nb"))
    result = dict(setup=setup,axes={k:v.tolist() for k,v in reference.items()},sets=sets,counts=counts,
                  matched=first,cross_forward=cross,cross_missing=missed,exclusive=first and not cross and not missed)
    write_json(ROOT/"reports/transfer6.json",result)
    print(counts,first,cross,missed)
    print({k:[p for p,t in v["tests"]["residual"].items() if t["state"]=="forward"] for k,v in sets.items()})
    print([(k,c,r["ipa"],r["issues"]) for k,v in sets.items() for c,r in v["items"].items() if r["issues"]])


if __name__=="__main__":
    run()
