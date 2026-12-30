"""Separate crop position from imposed spectral tilt. No audio files are written."""
from hashlib import sha256
from importlib.metadata import version
import io
import json
from pathlib import Path
import platform
import sys
import wave

import numpy as np

if __package__ in ("", None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.tense import RATE, ROOT, GROUPS, h1h2, rms

PLAN = "docs/tense6-plan.md"
FILES = [PLAN, "scripts/tense6.py", "scripts/tense.py", "scripts/windows_abx.py",
         "reports/tense.json", "reports/abx-windows.json"]
TIMES = (50, 80, 110)
WINDOWS = (32, 48, 64)
FREQ = (135, 132, 138)
CELLS = [(t, w, f) for t in TIMES for w in WINDOWS for f in FREQ]
SIZE = round(.160 * RATE)
EDGE = round(.005 * RATE)
MIDDLE = slice(round(.040 * RATE), round(.120 * RATE))
ATTENUATE = 10**(-6/20)


def check(ok, why):
    if not ok:
        raise ValueError(why)


def load(rec):
    raw = (ROOT / rec["file"]).read_bytes()
    check(sha256(raw).hexdigest() == rec["sha256"], rec["file"])
    with wave.open(io.BytesIO(raw), "rb") as w:
        check(w.getparams()[:3] == (1, 2, RATE), "PCM layout")
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)/32768


def published(rec, original):
    start = rec["start"]
    w = original[start:start+SIZE].copy()
    fade = .5 - .5*np.cos(np.linspace(0, np.pi, EDGE))
    w[:EDGE] *= fade
    w[-EDGE:] *= fade[::-1]
    gain = .095 / rms(w)
    check(abs(gain - rec["gain"]) < 1e-10, "gain")
    y = load(rec)
    check(np.array_equal(np.rint(w*gain*32767), y*32768), "published crop")
    return y


def distance(x, y):
    a, b = x[MIDDLE], y[MIDDLE]
    check(min(rms(a), rms(b)) > 0, "silence in central interval")
    return float(rms(a/rms(a)-b/rms(b)))


def measure(x):
    return [h1h2(x, round(t*RATE/1000), freq, ms) for t, ms, freq in CELLS]


def compare(x, y):
    d = [None if a is None or b is None else round(a-b, 4) for a, b in zip(x, y)]
    if None in d:
        return dict(delta_dB=d, state="unavailable")
    state = ("drop" if min(d) >= 3 else "null" if max(map(abs, d)) <= 1 else "mixed")
    return dict(delta_dB=d, state=state, min_dB=min(d), max_dB=max(d),
                min_at=CELLS[d.index(min(d))], max_at=CELLS[d.index(max(d))],
                n_drop=sum(v >= 3 for v in d), n_null=sum(abs(v) <= 1 for v in d))


def analyze(name, original, windows):
    check(original["eligible"] and windows["test"]["eligible"], name)
    rec = original["records"]
    signals = {k:load(rec[k]) for k in "ABCD"}
    items = dict(zip("AD", windows["items"]))
    check(all(rec[k]["sha256"] == r["source"] for k, r in items.items()), "source")
    pub = {k:published(items[k], signals[k]) for k in "AD"}
    a, d = (items[k]["start"] for k in "AD")
    x = signals["A"][a:a+SIZE]
    y = {k:v[d:d+SIZE] for k,v in signals.items()}
    shifted = (a-d)*1000/RATE
    out = dict(original_sha256={k:rec[k]["sha256"] for k in "ABCD"},
               published_sha256={k:r["sha256"] for k,r in items.items()},
               starts={"A":a, "D":d}, shift_ms=shifted, aligned=abs(shifted) <= 1,
               published_AD=compare(*[measure(pub[k]) for k in "AD"]))
    # The widest combination [18,142] ms also encloses the RMS interval.
    last = d+round(.110*RATE)-round(.064*RATE)//2+round(.064*RATE)
    stop = original["bounds"]["cut_sample"]-original["bounds"]["taper_samples"]
    out.update(last_exclusive_sample=last, fade_begin=stop)
    if last > stop or min(a,d)<0 or min(map(len, y.values()))<SIZE:
        return dict(out, eligible=False, issue="reaches fade or exceeds file")
    y.update(old=x, scaled=ATTENUATE*y["A"])
    values = {k:measure(v) for k,v in y.items()}
    contrasts = {i+j:compare(values[i], values[j]) for i,j in
                 (("A","B"),("C","D"),("A","D"),("A","C"),("B","D"),("D","A"),
                  ("A","A"),("A","scaled"),("old","A"))}
    different = ("AB", "CD", "AD")
    null = ("AC", "BD", "AA", "Ascaled")
    check_null = {k:contrasts[k]["state"]=="null" for k in null}
    check_drop = {k:contrasts[k]["state"]=="drop" for k in different}
    check_reverse = contrasts["DA"]["state"] in ("mixed", "null")
    copy = distance(y["A"], y["A"])
    scaled = distance(y["A"], y["scaled"])
    quantized = distance(y["B"], pub["D"])
    offset = distance(x, y["A"])
    exact = {k:np.array_equal(y[k[0]][MIDDLE],y[k[1]][MIDDLE]) for k in ("AC","BD")}
    passed = (all(check_null.values()) and all(check_drop.values()) and check_reverse
              and max(copy, scaled) <= 1e-9 and quantized <= .001 and all(exact.values()))
    return dict(out, spectral=contrasts, exact_samples=exact,
                rms_residual=dict(copy=copy, scaled=scaled, B_vs_published_D=quantized, offset=offset),
                offset_above_1pct=offset>.01, eligible=passed)


def review():
    hashes = {p:sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    original = json.loads((ROOT/"reports/tense.json").read_bytes())["pairs"]
    windows = json.loads((ROOT/"reports/abx-windows.json").read_bytes())["groups"]["tense"]
    check(set(original)==set(windows)==set(GROUPS), "six matching groups required")
    pairs = {k:analyze(k,original[k],windows[k]) for k in GROUPS}
    return dict(hashes=hashes, rate=RATE, crop_samples=SIZE, center_interval_samples=[MIDDLE.start, MIDDLE.stop],
                cells_ms_ms_Hz=CELLS, criterion_dB=3, null_dB=1, python=platform.python_version(),
                packages={k:version(k) for k in ("numpy", "scipy", "praat-parselmouth")}, pairs=pairs)


if __name__=="__main__":
    result = review()
    dest = ROOT/"reports/tense6.json"
    dest.write_bytes((json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
    for name, row in result["pairs"].items():
        print(name, row["eligible"], row.get("issue",""), round(row["shift_ms"],2),
              {k:round(v,6) for k,v in row.get("rms_residual",{}).items()})
        for label, cell in [("published", row["published_AD"]), *row.get("spectral",{}).items()]:
            if label in ("published","oldA","AD","AB","CD"):
                print(label, cell["state"], cell.get("min_dB"), cell.get("max_dB"), cell.get("n_drop"), cell.get("min_at"))
