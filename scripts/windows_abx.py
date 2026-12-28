"""A separate, time-limited ABX condition. Preserve the full originals."""
from pathlib import Path
import io
import sys
import wave

import numpy as np
import parselmouth as pm

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.abx_duration import spans, RATE, LEVELS
from scripts.fourth import load, ROOT, require
from scripts.segments import write_json, decode, voiced, digest

SIZE = round(.16*RATE)
EDGE = round(.005*RATE)
RMS = .095


def onset(y):
    for n in range(int(len(y)*1000/RATE)-4):
        start,end=round(n*RATE/1000),round((n+5)*RATE/1000)
        if end<=len(y):
            yield start,np.mean(y[start:end]**2)


def window(rec,family):
    src=(ROOT/rec["file"]).read_bytes()
    require(digest(src)==rec["sha256"],rec["file"])
    snd=decode(src)
    y=snd.values[0]
    if family=="ng":
        frames=list(onset(y))
        threshold=max(power for _,power in frames)*10**(-35/10)
        start=next(i for i,power in frames if power>=threshold)
    else:
        t,_=voiced(snd)
        start=round(float(np.median(t))*RATE)-SIZE//2
    require(0<=start<=len(y)-SIZE,"window bounds")
    w=y[start:start+SIZE].copy()
    fade=.5-.5*np.cos(np.linspace(0,np.pi,EDGE))
    w[:EDGE]*=fade
    w[-EDGE:]*=fade[::-1]
    gain=RMS/np.sqrt(np.mean(w*w))
    w*=gain
    require(np.max(abs(w))<1,"would clip")
    buf=io.BytesIO()
    with wave.open(buf,"wb") as wav:
        wav.setparams((1,2,RATE,0,"NONE","not compressed"))
        wav.writeframes(np.rint(w*32767).astype("<i2").tobytes())
    raw=buf.getvalue()
    z=decode(raw).values[0]
    path=ROOT/"audio/windows"/(digest(raw)+".wav")
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(raw)
    rms=float(np.sqrt(np.mean(z*z)))
    return dict(source=rec["sha256"],start=start,gain=float(gain),samples=len(z),rms=rms,
                error_dB=float(20*np.log10(rms/RMS)),peak=float(np.max(abs(z))),
                active_samples=spans(z),file=path.relative_to(ROOT).as_posix(),sha256=digest(raw))


def gate(a,b):
    issues=[]
    if a["sha256"]==b["sha256"]:
        issues.append("duplicate")
    if any(r["samples"]!=SIZE or r["peak"]>.92 or abs(r["error_dB"])>.05 for r in (a,b)):
        issues.append("level_or_length")
    gaps=[round((y-x)*1000/RATE,5) for x,y in zip(a["active_samples"],b["active_samples"])]
    if max(map(abs,gaps))>10:
        issues.append("activity")
    return dict(delta_ms=gaps,issues=issues,eligible=not issues)


def main():
    result={}
    for family,pairs in load("reports/abx-duration.json")["groups"].items():
        groups=result[family]={}
        for name,p in pairs.items():
            a,b=[window(r,family) for r in p["items"]]
            groups[name]=dict(items=[a,b],test=gate(a,b),negative=gate(a,a))
            require(not groups[name]["negative"]["eligible"],name)
            if not groups[name]["test"]["eligible"]:
                print(name,groups[name]["test"])
        print(family,sum(g["test"]["eligible"] for g in groups.values()),"/",len(groups))
    inputs=("scripts/windows_abx.py","scripts/abx_duration.py","scripts/acoustics.py",
            "docs/window-plan.md","reports/abx-duration.json")
    write_json(ROOT/"reports/abx-windows.json",dict(groups=result,
               hashes={p:digest((ROOT/p).read_bytes()) for p in inputs},levels_dB=LEVELS,
               rate=RATE,size=SIZE,edge=EDGE,rms=RMS,numpy=np.__version__,praat=pm.PRAAT_VERSION))


if __name__=="__main__":
    main()
