"""Render the *same* aligned samples used by onset5.read_sample, without rescaling."""
import io
from pathlib import Path
import sys
import wave
import numpy as np

if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.onset5 import read_sample, SIZE, EDGE, RMS, RATE, load, digest, require
from scripts.six_audio import ROOT, DIR, save, write_json, decode


def render():
    DIR.mkdir(parents=True,exist_ok=True)
    rows = {}
    for key,groups in load("six-audio")["onsets"]["samples"].items():
        for name,items in groups.items():
            for i,r in enumerate(items):
                y = read_sample(r,True)
                buf = io.BytesIO()
                with wave.open(buf,"wb") as w:
                    w.setparams((1,2,RATE,0,"NONE","not compressed"))
                    w.writeframes(np.rint(32768*y).astype("<i2").tobytes())
                raw = buf.getvalue()
                require(np.array_equal(decode(raw).values[0],y),"PCM mismatch")
                rows[f"{key}:{name}:{i}"] = dict(source=r["sha256"],**save(raw))
    hashes = {p:digest(p) for p in ("scripts/windows6.py","scripts/onset5.py","scripts/windows_abx.py",
                                   "reports/six-audio.json")}
    return dict(hashes=hashes,samples=SIZE,fade=EDGE,rms=RMS,rate=RATE,rows=rows)


if __name__=="__main__":
    result = render()
    write_json(ROOT/"reports/windows6.json",result)
    print(len(result["rows"]),result["samples"],result["rate"])
