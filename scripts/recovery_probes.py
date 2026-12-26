"""Small pre-specified consonant challenges. No automatic repair of an echo."""
from pathlib import Path
import sys
import numpy as np
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.segments import ROOT, Plan, initialize, digest, render, decode, voiced, write_json, sr

PLAN = "docs/recovery-plan.md"
OUT = ROOT/"audio/recovery"


def score(raw, kind):
    sound = decode(raw)
    y = sound.values[0]
    length, stride = round(.010*sr), round(.001*sr)
    frames = np.lib.stride_tricks.sliding_window_view(y, length)[::stride]
    t = (np.arange(len(frames))*stride + length/2)/sr
    if kind == "ld":
        db = 10*np.log10(np.mean(frames**2,axis=1)+1e-14)
        t0 = t[np.flatnonzero(db >= db.max()-30)[0]]
        def depth(i):
            dt = t-t[i]
            left = np.median(db[(dt >= -.045) & (dt <= -.025)])
            right = np.median(db[(dt >= .025) & (dt <= .045)])
            return min(left, right)-db[i]
        values = [(depth(i),i) for i in np.where((t >= t0+.060) & (t <= t0+.200))[0]]
        result, i = max(values)
        return round(float(result),4), round(float((t[i]-t0)*1000),3)
    power = abs(np.fft.rfft(frames*np.hanning(length),axis=1))**2
    f = np.fft.rfftfreq(length,1/sr)
    band = lambda a: power[:,(f>=a)&(f<8000)].sum(axis=1)
    hi = np.flatnonzero(band(2000)>=band(80).max()*10**(-3.5))
    if not len(hi):
        return None, None
    return round(float(1000*(t[hi[-1]]-voiced(sound)[0][-1])),4), round(float(t[hi[-1]]*1000),3)


def main():
    config = initialize()
    OUT.mkdir(parents=True,exist_ok=True)
    rows = {}
    def probe(label, voice, ph, ipa, kind=None):
        raw, row = render(Plan(voice,ph,ipa,()))
        if raw is not None:
            (OUT/(row["sha256"]+".wav")).write_bytes(raw)
            if kind:
                row["score"],row["location_ms"] = score(raw,kind)
        rows[label] = row

    pairs = {"ld":[], "k":[]}
    for v in "eau":
        for onset in ("ld","l"):
            probe(onset+v,"es",onset+"'"+v,onset+v,"ld")
        pairs["ld"].append(["ld"+v,"l"+v])
    for start,v in [("tsjw","ə"),("t","a"),("m","i")]:
        name = start+v
        for tail in ("k",""):
            probe(name+tail,"es",start+"'"+v.replace("ə","@")+tail,name+tail,"k")
        pairs["k"].append([name+"k",name])
    for voice in ("es","en","de"):
        probe(voice+"-lɑɦ",voice,"l'Ah<","lɑɦ")
    results = {}
    for kind,tests in pairs.items():
        limit = 6 if kind=="ld" else 20
        data = []
        for left,right in tests:
            x,y = rows[left],rows[right]
            ok = all(not r["issues"] and r.get("score") is not None for r in (x,y))
            diff = round(x["score"]-y["score"],4) if ok else None
            data.append(dict(pair=[left,right],delta=diff,passed=ok and diff>=limit,
                             reversed_passed=(-diff>=limit) if ok else None,
                             copied_passed=(0>=limit) if ok else None))
        results[kind] = dict(minimum=limit,tests=data,eligible=all(
            d["passed"] and not d["reversed_passed"] and not d["copied_passed"] for d in data))
    report = dict(parameters=config,plan_sha256=digest((ROOT/PLAN).read_bytes()),
                  script_sha256=digest(Path(__file__).read_bytes()),probes=rows,results=results)
    write_json(ROOT/"reports/recovery-probes.json",report)
    print(results)
    print([(k,r["ipa"],r["issues"]) for k,r in rows.items() if r["issues"]])


if __name__ == "__main__":
    main()
