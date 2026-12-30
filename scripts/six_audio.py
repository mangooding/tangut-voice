"""Reproduce the sixth-round experiments in docs/six-plan.md."""
import sys
from pathlib import Path
from collections import Counter
import numpy as np

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.segments import ROOT, initialize, sr, render, Plan, voiced, decode, measure, gate, digest, write_json
from scripts import onset5, breathy, tense
from scripts.windows_abx import onset

DIR = ROOT/"audio/six"


def save(raw):
    sha = digest(raw)
    path = DIR/(sha+".wav")
    path.write_bytes(raw)
    return dict(file=path.relative_to(ROOT).as_posix(), sha256=sha)


def probe(voice, ph, target):
    raw, row = render(Plan(voice, ph, target, ()))
    if raw is not None:
        row.update(save(raw))
    return raw, row


def timing(raw):
    snd = decode(raw)
    times, _ = voiced(snd)
    frames = list(onset(snd.values[0]))
    threshold = max(p for _, p in frames)*10**(-35/10)
    start = next(i for i, p in frames if p >= threshold)
    return dict(first_active=start, first_voiced_s=float(times[0]),
                lag_ms=float(1000*(times[0]-start/sr)), samples=snd.values.shape[1])


def factorial(raw):
    bounds, outputs = tense.aimed(raw)
    rows = {k:{**tense.inspect(v, bounds), **save(v)} for k,v in outputs.items()}
    a = rows["A"]
    dif = {k:tense.contrast(a,b) for k,b in rows.items()}
    dif["reverse"] = tense.contrast(rows["D"],a)
    checks = dict(quality=all(dif[k]["matched"] for k in "BCD"),
                  spectrum_only=dif["B"]["spectral"] and dif["B"]["duration_unchanged"],
                  time_only=dif["C"]["spectrum_unchanged"] and dif["C"]["duration"],
                  joint=dif["D"]["joint"], gain_invariant=dif["gain_only"]["spectrum_unchanged"],
                  reject_negatives=all(not dif[k]["joint"] for k in ("A","reverse","gain_only","B","C")))
    return dict(bounds=bounds, files=rows, differences=dif, checks=checks, passed=all(checks.values()))


def positive(a,b,method):
    trials = {name:method(x,y) for name,x,y in
              [("actual",a,b), ("reverse",b,a), ("copy_a",a,a), ("copy_b",b,b)]}
    trials["passed"] = not a["issues"] and not b["issues"] and all(
        v["passed"] == (k=="actual") for k,v in trials.items())
    return trials


def tense_test():
    cases = {}
    for s in ("thi","tsi","tshi","tsa","tsha","tsu","tshu"):
        raw,row = probe("es",s[:-1]+"'"+s[-1],s)
        if raw:
            row.update(timing(raw))
            if s.endswith("i"):
                row["test"] = factorial(raw)
        cases[s] = row
    def compare(a,b):
        lag = a["lag_ms"]-b["lag_ms"]
        return dict(diff_ms=lag, passed=lag>=15)
    aspiration = {v:positive(cases["tsh"+v],cases["ts"+v],compare) for v in "aui"}
    ok = all(not r["issues"] and r.get("test",{}).get("passed",True) for r in cases.values())
    return dict(cases=cases, aspiration=aspiration, passed=ok and all(x["passed"] for x in aspiration.values()))


def f2(raw):
    snd = decode(raw)
    t,_ = voiced(snd)
    l,r = t[0]+(t[-1]-t[0])*np.array([.1,.45])
    out = {}
    for limit in (4500,5000,5500):
        f = snd.to_formant_burg(.005,5,limit,.025,50)
        series = [float(f.get_value_at_time(2,q)) for q in f.xs() if l<=q<=r]
        data = [v for v in series if np.isfinite(v)]
        out[str(limit)] = dict(frames=len(data),q25=float(np.quantile(data,.25)) if len(data)>=5 else None)
    return out


def tail(raw):
    start,end,mixed,air = breathy.mix(raw)
    rows = {}
    for name,w in (("base",raw),("mixed",mixed),("air",air)):
        m = measure(w)
        rows[name] = dict(**save(w), metrics=m, issues=gate(m), tail=breathy.check(w,end))
    a,b,c = (r["tail"] for r in rows.values())
    trials = dict(actual=breathy.compare(a,b), reverse=breathy.compare(b,a),
                  copy=breathy.compare(a,a), air=breathy.compare(a,c))
    same = all(len(w)==len(raw) and w[44:44+start*2]==raw[44:44+start*2] for w in (mixed,air))
    ok = same and not rows["mixed"]["issues"] and not rows["base"]["issues"] and all(
        v["passed"]==(k=="actual") for k,v in trials.items())
    return dict(start=start, end=end, files=rows, same_prefix_and_length=same, trials=trials, passed=ok)


def final_test():
    rows = {}
    for stem in ("m","n","rw","ndZw","r","ndZ","dZw"):
        raw,r = probe("fr",stem+"'I",stem.replace("r","ʁ").replace("Z","ʒ")+"ɪ")
        if raw:
            r.update(timing(raw), f2=f2(raw))
            if stem in ("m","n","rw","ndZw"):
                r["tail"] = tail(raw)
        rows[stem] = r
    def glide(a,b):
        ms = (a["samples"]-b["samples"])*1000/sr
        delta = {}
        for limit,values in a["f2"].items():
            f,g = values["q25"],b["f2"][limit]["q25"]
            delta[limit] = None if None in (f,g) else g-f
        return dict(growth_ms=ms, lower_Hz=delta, passed=ms>=15 and all(v is not None and v>=80 for v in delta.values()))
    def nasal(a,b):
        ms = (a["samples"]-b["samples"])*1000/sr
        lag = b["lag_ms"]-a["lag_ms"]
        return dict(growth_ms=ms, earlier_ms=lag, passed=ms>=20 and lag>=15)
    glides = {k:positive(rows[k],rows[k[:-1]],glide) for k in ("rw","ndZw")}
    pre = positive(rows["ndZw"],rows["dZw"],nasal)
    ready = all(rows[k]["tail"]["passed"] for k in ("m","n"))
    passed = {k:ready and v["passed"] and rows[k]["tail"]["passed"] and (k=="rw" or pre["passed"])
              for k,v in glides.items()}
    return dict(cases=rows, glides=glides, nasal=pre, passed=passed)


def onsets():
    groups = {"ng":"Ng", "nd":"nd", "mb":"mb"}
    rows, waves = {}, {}
    for voice in ("es","pl","en"):
        for v in "aiu":
            key = voice+":"+v
            rows[key],waves[key] = {},{}
            for name,pair in groups.items():
                items = [probe(voice,c+"'"+v,{"N":"ŋ","g":"ɡ"}.get(c,c)+v)[1] for c in pair]
                rows[key][name] = items
                if not any(i["issues"] for i in items):
                    waves[key][name] = [onset5.read_sample(i,True) for i in items]
    folds = {}
    for key,tests in waves.items():
        training = [k for k in waves if all(a!=b for a,b in zip(k.split(":"),key.split(":")))]
        axes = {"base":[], "residual":[]}
        for k in training:
            d = {name:onset5.difference(pair,10) for name,pair in waves[k].items()}
            if d.get("ng") is not None:
                axes["base"].append(d["ng"])
                if d.get("nd") is not None and d.get("mb") is not None:
                    axes["residual"].append(d["ng"]-(d["nd"]+d["mb"])/2)
        result = dict(training=training)
        for mode,values in axes.items():
            axis = np.mean(values,axis=0) if len(values)==4 else None
            if axis is not None and onset5.rms(axis)<1e-8:
                axis = None
            scores = {k:onset5.evaluate(tests[k],"early",axis) if k in tests else {"state":"abstain"}
                      for k in groups}
            result[mode] = dict(axis=None if axis is None else axis.tolist(), tests=scores)
        folds[key] = result
    totals = {mode:{k:dict(Counter(r[mode]["tests"][k]["state"] for r in folds.values()))
                    for k in groups} for mode in axes}
    ok = all("abstain" not in c and c.get("forward",0)==(9 if k=="ng" else 0)
             for k,c in totals["residual"].items())
    return dict(samples=rows, folds=folds, totals=totals, specific=ok)


def main():
    DIR.mkdir(parents=True,exist_ok=True)
    setup = initialize()
    for path in ["scripts/"+s+".py" for s in ("six_audio","tense","breathy","windows_abx","onset5")]+[
            "docs/six-plan.md","reports/secondary-sources.tsv"]:
        setup["source_sha256"][path] = digest((ROOT/path).read_bytes())
    a,b,c = tense_test(),final_test(),onsets()
    write_json(ROOT/"reports/six-audio.json", dict(setup=setup,tense=a,final=b,onsets=c))
    print(a["passed"],{k:v["actual"] for k,v in a["aspiration"].items()})
    print([(k,v["test"]["checks"]) for k,v in a["cases"].items() if "test" in v])
    print(b["passed"],{k:v["actual"] for k,v in b["glides"].items()},b["nasal"]["actual"])
    print({k:v["tail"]["trials"]["actual"] for k,v in b["cases"].items() if "tail" in v})
    print(c["totals"], c["specific"])


if __name__=="__main__":
    main()
