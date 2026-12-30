"""Nishida's written final ɦ: an explicit, testable two-stage approximation."""
import io
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.ndimage import gaussian_filter1d
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.segments import ROOT, render, Plan, digest, write_json, initialize, sr, voiced, decode, gate, measure

FOLDER = ROOT/"audio/fifth"
PLAN="docs/tail-plan.md"
SEED=1729


def pcm(y):
    if np.max(abs(y))>=1:
        raise ValueError("Would clip")
    buf=io.BytesIO()
    with wave.open(buf,"wb") as f:
        f.setparams((1,2,sr,0,"NONE","not compressed"))
        f.writeframes(np.rint(y*32768).astype("<i2").tobytes())
    return buf.getvalue()


def mix(raw):
    sound=decode(raw)
    y=sound.values[0]
    end=round(voiced(sound)[0][-1]*sr)
    start=end-round(.125*sr)
    ref=y[start-round(.020*sr):end]
    if start<round(.020*sr):
        raise ValueError("No usable tail")
    # Smooth over harmonics before shaping a deterministic aspiration source.
    n=len(y)-start
    spectrum=abs(np.fft.rfft(ref*np.hanning(len(ref)),nfft:=max(n,len(ref))))**2
    power=gaussian_filter1d(spectrum,180*nfft/sr)
    f=np.fft.rfftfreq(nfft,1/sr)
    power*=np.minimum(1,(f/1100)**2)
    noise=np.random.default_rng(SEED).standard_normal(nfft)
    colored=np.fft.irfft(np.fft.rfft(noise)*np.sqrt(power),nfft)[:n]
    env=np.sqrt(gaussian_filter1d(y[start:]**2,.008*sr))
    env[-round(.012*sr):]*=np.linspace(1,0,round(.012*sr))
    colored*=env/np.sqrt(np.mean(colored**2))
    ramp=.5-.5*np.cos(np.pi*np.clip(np.arange(n)/round(.035*sr),0,1))
    def model(periodic,air):
        z=y.copy()
        z[start:]+=ramp*((periodic-1)*z[start:]+air*colored)
        return pcm(z)
    return start,end,model(.72,.45),model(0,.45)


def check(raw,end):
    snd=decode(raw)
    left,right=end-round(.085*sr),end-round(.020*sr)
    a=snd.values[0,left:right]
    a=a-a.mean()
    r=max(float(np.dot(a[k:],a[:-k])/(np.linalg.norm(a[k:])*np.linalg.norm(a[:-k])+1e-18))
          for k in range(round(sr/143),round(sr/127)+1))
    t,hz=voiced(snd)
    f=hz[(t*sr>=left)&(t*sr<right)]
    return dict(periodicity=r,frames=len(f),Hz=float(np.median(f)) if len(f) else None)


def compare(a,b):
    drop=a["periodicity"]-b["periodicity"]
    ok=drop>=.08 and b["periodicity"]>=.50 and b["frames"]>=6 and 127<=b["Hz"]<=143
    return dict(drop=drop,passed=ok)


def store(raw):
    filename=FOLDER/(digest(raw)+".wav")
    filename.write_bytes(raw)
    return dict(sha256=digest(raw),file=filename.relative_to(ROOT).as_posix())


def produce(c,v):
    target=c+v
    raw,row=render(Plan("de",c+"'"+("A" if v=="ɑ" else "O"),target,()))
    if raw is None:
        return dict(base=row,passed=False)
    start,end,tail,air=mix(raw)
    files={}
    for name,data in (("base",raw),("mixed",tail),("air",air)):
        m=measure(data)
        files[name]=dict(**store(data),metrics=m,issues=gate(m),tail=check(data,end))
    a,b,x=(files[k]["tail"] for k in ("base","mixed","air"))
    tests={"actual":compare(a,b),"reverse":compare(b,a),"copy":compare(a,a),"air":compare(a,x)}
    same=all(len(r)==len(raw) and r[44:44+start*2]==raw[44:44+start*2] for r in [tail,air])
    ok=same and not row["issues"] and not files["mixed"]["issues"] and all(
        item["passed"]==(name=="actual") for name,item in tests.items())
    return dict(base_engine=row,files=files,start=start,end=end,same_prefix_and_length=same,
                tests=tests,passed=ok)


def main():
    FOLDER.mkdir(exist_ok=True,parents=True)
    setup=initialize()
    for path in (PLAN,"scripts/breathy.py","reports/secondary-sources.tsv"):
        setup["source_sha256"][path]=digest((ROOT/path).read_bytes())
    setup.update(aspiration_seed=SEED, gaussian_hz=180,emphasis_corner_Hz=1100,
                 envelope_sigma_ms=8,fade_out_ms=12,mix=[.72,.45],ramp_ms=35,
                 transition_ms=125,window_before_end_ms=[85,20],period_band=[127,143],
                 min_frames=6,min_correlation=.50,min_drop=.08,min_F1_Hz=60)
    groups={}
    for c in "mnl":
        items={v:produce(c,v) for v in "ɑɔ"}
        tests={}
        if all("files" in item for item in items.values()):
            for mode in ("base","mixed"):
                a,b=(item["files"][mode]["metrics"]["mid_F1_hz"] for item in items.values())
                tests[mode]=dict(gap_Hz=round(a-b,1),passed=a-b>=60,reverse=b-a>=60,copy=a-a>=60)
        passed=all(r["passed"] for r in items.values()) and len(tests)==2 and all(
            t["passed"] and not t["reverse"] and not t["copy"] for t in tests.values())
        groups[c]=dict(items=items,F1=tests,passed=passed)
        print(c,passed,tests)
        for v,item in items.items():
            print(v,item["passed"],[(k,round(v["tail"]["periodicity"],3),v["tail"]["frames"],v["issues"]) for k,v in item.get("files",{}).items()])
    raw,row=render(Plan("pl","dZ'yw","dʒɨw",()))
    if raw:
        row.update(store(raw))
    print(row["ipa"],row["issues"])
    write_json(ROOT/"reports/breathy.json",dict(setup=setup,groups=groups,context=row,
               eligible=all(p["passed"] for p in groups.values())))


if __name__=="__main__":
    main()
