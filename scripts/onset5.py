"""Pair-wise spectral direction, leaving the test voice out. No synthesis."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import platform
import sys

import numpy as np

if __package__ in ("", None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.acoustics import RATE, decode
from scripts.windows_abx import EDGE, RMS, SIZE, onset

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ("docs/onset5-plan.md", "scripts/onset5.py", "scripts/acoustics.py",
          "scripts/windows_abx.py", "reports/abx-windows.json", "reports/abx-duration.json",
          "reports/nasal.json", "reports/nasal-timing.json")
BANDS = [80, 500, 1000, 1500, 2000, 3000, 4000, 6000, 8000]
STARTS = {"early": [5, 10, 15], "late": [115, 120, 125]}
FRAME = round(.020 * RATE)
WIN = np.hanning(FRAME)
NFFT = 1024
CUTS = np.searchsorted(np.fft.rfftfreq(NFFT, 1/RATE), BANDS)
ATTENUATE = 10**(-6/20)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256((ROOT/path).read_bytes()).hexdigest()


def load(name):
    return json.loads((ROOT/f"reports/{name}.json").read_bytes())


def rms(y):
    return float(np.sqrt(np.mean(y*y)))


def read_sample(row, align):
    raw = (ROOT/row["file"]).read_bytes()
    require(sha256(raw).hexdigest() == row["sha256"], row["file"])
    y = decode(raw).values[0]
    # For existing controls only, reproduce the fourth-round frame in memory.
    if align:
        frames = list(onset(y))
        threshold = max(v for _,v in frames)*10**(-35/10)
        start = next(i for i,v in frames if v>=threshold)
        y = y[start:start+SIZE].copy()
        require(len(y)==SIZE and rms(y)>0, "alignment")
        fade = .5-.5*np.cos(np.linspace(0, np.pi, EDGE))
        y[:EDGE] *= fade
        y[-EDGE:] *= fade[::-1]
        y *= RMS/rms(y)
        require(np.max(abs(y)) < 1, "clipping")
        y = np.rint(y*32767).astype("<i2")/32768.
    require(len(y)==SIZE and abs(20*np.log10(rms(y)/RMS))<=.05, "window quality")
    return y


def profile(y, offset):
    start = round(offset*RATE/1000)
    x = y[start:start+FRAME]
    if len(x)!=FRAME or not rms(x) or rms(x)<.01*rms(y):
        return None
    spectrum = abs(np.fft.rfft(x*WIN, NFFT))**2
    power = np.array([spectrum[a:b].sum() for a,b in zip(CUTS, CUTS[1:])])
    if not power.sum():
        return None
    values = 10*np.log10(np.maximum(power/power.sum(), 1e-6))
    return values-values.mean()


def difference(waves, offset):
    a,b = (profile(y, offset) for y in waves)
    return None if a is None or b is None else a-b


def reference(voice, phase, samples):
    folds = {}
    for key,waves in samples.items():
        other = key.split(":")[0]
        if other!=voice:
            folds.setdefault(other, [])
            vector = difference(waves, STARTS[phase][1])
            if vector is not None:
                folds[other].append(vector)
    counts = {k:len(v) for k,v in folds.items()}
    if not folds or not all(counts.values()):
        return None,counts
    axis = np.mean([np.mean(v,axis=0) for v in folds.values()],axis=0)
    return (axis if rms(axis)>0 else None),counts


def state(scores):
    if None in scores:
        return "abstain"
    if min(scores)>=3:
        return "forward"
    if max(scores)<=-3:
        return "reverse"
    return "mixed"


def close(a,b):
    if a is None or b is None:
        return a is b
    return abs(a-b)<.001


def evaluate(waves, phase, axis):
    a,b = waves
    def score(pair):
        values = []
        for t in STARTS[phase]:
            v = difference(pair,t)
            value = None if axis is None or v is None else float(np.mean(axis*v)/rms(axis))
            values.append(value)
        return values
    main = score((a,b))
    rev = score((b,a))
    copy = [score((a,a)), score((b,b))]
    gain = [score((a*ATTENUATE,b)),score((a,b*ATTENUATE))]
    require(all(x is None or x==0 for xs in copy for x in xs), "duplicate triggered")
    require(all(close(x,None if y is None else -y) for x,y in zip(main,rev)), "swap failed")
    for down in gain:
        require(state(down)==state(main) and all(close(x,y) for x,y in zip(down,main)), "gain failed")
    def rounded(xs):
        return [None if v is None else round(v,7) for v in xs]
    require(state(main)==state(rounded(main)), "rounding at threshold")
    return dict(state=state(main),scores_dB=rounded(main),swap=rounded(rev),
                copies=[rounded(x) for x in copy],attenuation=[rounded(x) for x in gain])


def run():
    library = load("nasal")
    windows = load("abx-windows")["groups"]["ng"]
    activity = load("abx-duration")["groups"]["ng"]
    timing = load("nasal-timing")["pairs"]
    require(len(windows)==16 and windows.keys()==library["library"]["pairs"].keys()==activity.keys(), "inventory")
    pairs,samples = {},{}
    for key,entry in windows.items():
        sources = library["library"]["pairs"][key]["items"]
        require(entry["test"]["eligible"] and
                [r["source"] for r in entry["items"]]==[s["sha256"] for s in sources]==
                [s["sha256"] for s in activity[key]["items"]], key)
        voice = key.split(":")[0]
        require(all(r["voice"]==voice for r in sources), "unmatched voices")
        pairs[key] = dict(voice=voice,ipa=[r["ipa"] for r in sources],
                          items=[{k:r[k] for k in ("file","sha256","source")} for r in entry["items"]],
                          stable_duration=activity[key]["active"]["stable"])
        samples[key] = [read_sample(r,False) for r in entry["items"]]
    axes,refs = {},{}
    for voice in sorted({r["voice"] for r in pairs.values()}):
        refs[voice] = {}
        for phase in STARTS:
            axis,counts = reference(voice,phase,samples)
            axes[voice,phase] = axis
            refs[voice][phase] = dict(training=counts,axis_dB=axis.round(8).tolist() if axis is not None else None)
    for key,row in pairs.items():
        for phase in STARTS:
            row[phase] = evaluate(samples[key],phase,axes[row["voice"],phase])
    controls = {}
    for key,group in (("m/b-je",timing["m/b-je"]),("n/d-je",timing["n/d-je"]),("legacy08",library["legacy08"])):
        items = group["items"]
        require(all(i["voice"]=="es" for i in items),"control voice")
        waves = [read_sample(r,True) for r in items]
        controls[key] = dict(items=[{k:r[k] for k in ("file","sha256","ipa")} for r in items],
                             early=evaluate(waves,"early",axes["es","early"]))
    def counts(keys):
        return {phase:dict(Counter(pairs[k][phase]["state"] for k in keys)) for phase in STARTS}
    by_voice = {v:counts([k for k,r in pairs.items() if r["voice"]==v]) for v in refs}
    no_duration = [k for k,r in pairs.items() if not r["stable_duration"]]
    require(set(no_duration)=={"es:Nw'e","es:Nw'i","es:Nw'o"},"duration stratum")
    return dict(hashes={p:digest(p) for p in INPUTS},python=platform.python_version(),numpy=np.__version__,
                bands_Hz=BANDS,rate_Hz=RATE,frame_samples=FRAME,nfft=NFFT,starts_ms=STARTS,
                relative_power_floor_dB=-60,relative_rms_floor_dB=-40,criterion_dB=3,
                held_out=refs,counts=counts(list(pairs)),by_voice=by_voice,
                no_stable_duration=counts(no_duration),pairs=pairs,controls=controls)


if __name__=="__main__":
    result = run()
    (ROOT/"reports/onset5.json").write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode())
    for key in ("counts","by_voice","no_stable_duration"):
        print(key,result[key])
    for k,r in {**result["pairs"],**result["controls"]}.items():
        print(k,r["early"]["state"],r["early"]["scores_dB"],r.get("late",{}).get("state"))
