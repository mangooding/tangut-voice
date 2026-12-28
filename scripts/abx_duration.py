"""Check duration cues without drawing perceptual conclusions."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.acoustics import decode, RATE
from scripts.fourth import load, ROOT, require

LEVELS = [-25,-35,-45]


def spans(y):
    starts = np.rint(np.arange(int(len(y)*1000/RATE))*RATE/1000).astype(int)
    ends = np.rint((np.arange(len(starts))+5)*RATE/1000).astype(int)
    valid = ends<=len(y)
    starts,ends = starts[valid],ends[valid]
    power = np.r_[0.,np.cumsum(y*y)]
    means = (power[ends]-power[starts])/(ends-starts)
    require(means.max()>0,"silence")
    out=[]
    for db in LEVELS:
        active=np.flatnonzero(means>=means.max()*10**(db/10))
        out.append(int(ends[active[-1]]-starts[active[0]]))
    return out


def classify(a,b):
    delta=np.subtract(b,a)
    return dict(samples=delta.tolist(), ms=(delta*1000/RATE).round(3).tolist(),
                stable=bool(np.all(delta*1000>=20*RATE) or np.all(delta*1000<=-20*RATE)))


def probe(row):
    raw=(ROOT/row["file"]).read_bytes()
    require(sha256(raw).hexdigest()==row["sha256"],row["file"])
    y=decode(raw).values[0]
    s=spans(y)
    controls=dict(copy=classify(s,s),gain=classify(s,spans(y*10**(-6/20))))
    require(not any(v["stable"] for v in controls.values()),"false positive")
    return dict(sha256=row["sha256"],file=row["file"],samples=len(y),active_samples=s,controls=controls)


def measure():
    data={}
    for family,group in (("ng",load("reports/nasal.json")["library"]["pairs"]),
                         ("tense",load("reports/tense.json")["pairs"])):
        results=data[family]={}
        for name,p in group.items():
            if family=="tense" and not p["eligible"]:
                continue
            a,b=map(probe,p["items"] if family=="ng" else [p["records"][k] for k in "AD"])
            delta=b["samples"]-a["samples"]
            d=classify(a["active_samples"],b["active_samples"])
            swapped=classify(b["active_samples"],a["active_samples"])
            require(swapped["stable"]==d["stable"] and swapped["samples"]==[-x for x in d["samples"]],"swap")
            results[name]=dict(items=[a,b], file_delta_samples=delta,file_delta_ms=round(delta*1000/RATE,3),
                               distinct_duration=delta!=0, active=d, swapped=swapped)
    return dict(levels_dB=LEVELS, fs=RATE, step_ms=1, window_ms=5, min_ms=20, numpy=np.__version__,
                hashes={k:sha256((ROOT/k).read_bytes()).hexdigest() for k in
                        ("scripts/abx_duration.py","scripts/acoustics.py","docs/abx-check.md",
                         "reports/nasal.json","reports/tense.json")}, groups=data)


if __name__=="__main__":
    from scripts.segments import write_json
    report=measure()
    write_json(ROOT/"reports/abx-duration.json",report)
    for family,pairs in report["groups"].items():
        print(family,len(pairs),sum(p["distinct_duration"] for p in pairs.values()),
              sum(p["active"]["stable"] for p in pairs.values()))
        print([(key,p["active"]["ms"]) for key,p in pairs.items() if p["active"]["stable"]])
