"""Separate changes to the waveform spectrum and voiced duration in marked pairs."""
from importlib.metadata import version
import io
import json
from pathlib import Path
import platform
import sys
import wave

import numpy as np
import parselmouth as pm
from scipy.signal import butter, sosfiltfilt

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.acoustics import ROOT, PITCH, RATE, decode, digest, measure, voiced
from scripts.segments import gate, write_json


GROUPS = {"ku": ["U+1732D", "U+173E1"], "ka": ["U+177F8", "U+1760B"],
          "tu": ["U+176ED", "U+1785E"], "ta": ["U+175FF", "U+17054"],
          "lu": ["U+174BF", "U+171F2"], "la": ["U+171B4", "U+17045"]}
WINDOWS = (40, 50, 60)
POSITIONS = (.40, .50, .60)


def rms(x):
    return np.sqrt(np.mean(np.square(x)))


def pcm(x):
    if not np.isfinite(x).all() or np.max(np.abs(x)) >= 1:
        raise ValueError("Clipping or non-finite samples")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        f.writeframes(np.rint(x*32768).astype("<i2").tobytes())
    return buf.getvalue()


def aimed(base):
    snd = decode(base)
    t, _ = voiced(snd)
    left, right = (int(round(t[k]*RATE)) for k in (0, -1))
    length = right - left
    x = snd.values[0]
    q = (np.arange(x.size)-left)/length
    mix = np.minimum(np.clip((q-.20)/.15, 0, 1),
                     np.clip((1.-q)*length/(.015*RATE), 0, 1))
    y = sosfiltfilt(butter(1, 190., "highpass", fs=RATE, output="sos"), x)
    gain = min(rms(x[left:right])/rms(y[left:right]), .949/np.max(np.abs(y)))
    tilted = (1-mix)*x + mix*gain*y
    cut = left + round(.82*length)
    taper = round(.012*RATE)

    def shorten(a):
        v = a[:cut].copy()
        v[-taper:] *= .5+.5*np.cos(np.linspace(0, np.pi, taper))
        return np.pad(v, (0, len(x)-right))

    bounds = dict(first_sample=left, last_sample=right, cut_sample=cut,
                  gain=float(gain), taper_samples=taper)
    outputs = dict(A=base, B=pcm(tilted), C=pcm(shorten(x)),
                   D=pcm(shorten(tilted)), gain_only=pcm(x*10**(-6/20)))
    return bounds, outputs


def h1h2(y, center, hz, ms):
    n = round(ms*RATE/1000)
    begin = center - n//2
    if begin < 0 or begin+n > len(y) or not np.isfinite(hz):
        return None
    windowed = y[begin:begin+n]*np.hanning(n)
    phase = -2j*np.pi*np.arange(n)*hz/RATE
    h1, h2 = [abs(np.dot(windowed, np.exp(k*phase))) for k in (1, 2)]
    if min(h1, h2) <= 1e-12:
        return None
    return round(float(20*np.log10(h1/h2)), 4)


def inspect(raw, bounds):
    snd = decode(raw)
    y = snd.values[0]
    t, hz = voiced(snd)
    left, right = bounds["first_sample"], bounds["last_sample"]
    centers = [left+round((right-left)*q) for q in POSITIONS]
    local = []
    for center in centers:
        idx = np.argmin(abs(t-center/RATE))
        local.append(float(hz[idx]) if abs(t[idx]-center/RATE) <= PITCH[0] else np.nan)
    individual, medians = {}, {}
    for ms in WINDOWS:
        values = [h1h2(y, i, f, ms) for i, f in zip(centers, local)]
        individual[str(ms)] = values
        medians[str(ms)] = None if None in values else float(np.median(values))
    m = measure(raw)
    return dict(sha256=digest(raw), metrics=m, gate=gate(m), centers=centers,
                median_F0_hz=round(float(np.median(hz)), 4),
                local_F0_hz=[round(f, 4) if np.isfinite(f) else None for f in local],
                span_ms=round(float(1000*(t[-1]-t[0])), 3),
                rms_dbfs=round(float(20*np.log10(rms(y[centers[0]:centers[-1]]))), 4),
                H1_H2_dB=individual, median_dB=medians)


def contrast(a, b):
    """Positive spectral drops compare uncorrected H1−H2 at identical time points."""
    change = {w: None if None in (v,b["median_dB"][w]) else round(v-b["median_dB"][w], 4)
              for w, v in a["median_dB"].items()}
    d = list(change.values())
    f0 = round(b["median_F0_hz"]-a["median_F0_hz"], 4)
    level = round(b["rms_dbfs"]-a["rms_dbfs"], 4)
    loss = round(100*(1-b["span_ms"]/a["span_ms"]), 3)
    tilt = None not in d and min(d) >= 3
    time = 10 <= loss <= 28
    def formant(key):
        x, y = a["metrics"][key], b["metrics"][key]
        return None if None in (x, y) else round(y-x, 1)
    return dict(drop_dB=change, shortening_pct=loss, delta_F0_hz=f0, delta_rms_dB=level,
                delta_F1_hz=formant("mid_F1_hz"), delta_F2_hz=formant("mid_F2_hz"),
                spectral=tilt, duration=time, joint=tilt and time,
                spectrum_unchanged=None not in d and max(map(abs, d)) <= 1,
                duration_unchanged=abs(b["span_ms"]-a["span_ms"]) <= 10,
                matched=abs(f0) <= 3 and abs(level) <= 3 and not a["gate"] and not b["gate"])


def analyze(write=False):
    paths = ["docs/tense-plan.md", "scripts/tense.py", "scripts/acoustics.py",
             "scripts/segments.py", "data/open-readings.json"]
    bank = json.loads((ROOT/"data/listening.json").read_bytes())
    text = json.loads((ROOT/"data/open-readings.json").read_bytes())["records"]
    report = dict(inputs={p:digest((ROOT/p).read_bytes()) for p in paths},
                  python=platform.python_version(), platform=platform.system(),
                  packages={k:version(k) for k in ("praat-parselmouth","scipy","numpy")},
                  praat=pm.PRAAT_VERSION, pitch=PITCH, sample_rate=RATE,
                  windows_ms=WINDOWS, positions=POSITIONS, pairs={})
    if write:
        (ROOT/"audio/tense").mkdir(parents=True, exist_ok=True)
    for name, codes in GROUPS.items():
        readings = [text[c] for c in codes]
        marked = name.translate(str.maketrans("au","ạụ"))
        if readings != [[name+"1", name+"1"], [marked+"1", name+"q1"]]:
            raise ValueError("Non-matched notation "+name)
        keys = {item[0] for c in codes for item in bank["routes"][c]}
        if len(keys) != 1:
            raise ValueError("Updated library, preserve the old control before comparing")
        key = next(iter(keys))
        fingerprint = bank["clips"][key][0]
        source = "audio/library/"+fingerprint+".wav"
        raw = (ROOT/source).read_bytes()
        if digest(raw) != fingerprint:
            raise ValueError(source)
        bounds, outputs = aimed(raw)
        records = {tag:inspect(data, bounds) for tag,data in outputs.items()}
        for tag in "ABCD":
            path = source if tag == "A" else f"audio/tense/{name}-{tag}.wav"
            records[tag]["file"] = path
            if write and tag != "A":
                (ROOT/path).write_bytes(outputs[tag])
        a, d = records["A"], records["D"]
        diffs = {tag:contrast(a,r) for tag,r in records.items()}
        diffs["reverse"] = contrast(d,a)
        start = bounds["first_sample"]
        unchanged_count = start + int(.20*(bounds["last_sample"]-start))
        before = decode(raw).values[0,:unchanged_count]
        checks = dict(base=not a["gate"],
                      unchanged_onset=all(np.array_equal(decode(outputs[k]).values[0,:unchanged_count], before)
                                          for k in "BCD"),
                      quality=all(diffs[k]["matched"] for k in "BCD"),
                      spectrum_only=diffs["B"]["spectral"] and diffs["B"]["duration_unchanged"],
                      time_only=diffs["C"]["spectrum_unchanged"] and diffs["C"]["duration"],
                      joint=diffs["D"]["joint"], gain_invariant=diffs["gain_only"]["spectrum_unchanged"],
                      reject_negatives=all(not diffs[k]["joint"] for k in ("A","reverse","B","C","gain_only")))
        report["pairs"][name] = dict(codes=codes, readings=readings, control=key, bounds=bounds,
                                     records=records, comparisons=diffs, checks=checks,
                                     eligible=all(checks.values()))
    return report


if __name__ == "__main__":
    summary = analyze(write=True)
    write_json(ROOT/"reports/tense.json", summary)
    for name, pair in summary["pairs"].items():
        print(name, pair["eligible"], [k for k,v in pair["checks"].items() if not v],
              pair["comparisons"]["D"])
