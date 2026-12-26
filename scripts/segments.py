"""Pre-registered segment probes, flat synthesis and engineering gates."""
from hashlib import sha256
from importlib.metadata import version
import ctypes
import io
import json
from pathlib import Path
import platform
import sys
import wave

import numpy as np
import parselmouth as pm
from parselmouth.praat import call
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[1]
if __package__ in ("", None):
    sys.path.insert(0, str(ROOT))
from scripts.acoustics import measure, decode, voiced
from scripts.phonemes import map_reading, Plan
from synthesis.engine import lib, sr, synth

SEED = 1729
SPEED = 108
FLAT = 135
PAD = (1000, 1700)
BAND = butter(2, [68, 7800], btype="bandpass", fs=sr, output="sos")
PROBES = "ma mi mu sa si su ka kha ki khi ku khu na ni nu".split()
DIAGNOSTICS = "ŋa ga mja śiə dźiə mə mɨ me mo mar kja ạ".split()


def digest(b):
    return sha256(b).hexdigest()


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode())


def initialize():
    if sr != 22050:
        raise ValueError(sr)
    lib.espeak_ng_SetRandSeed(SEED)
    lib.espeak_Info.restype = ctypes.c_char_p
    return {"eSpeak_NG":lib.espeak_Info(None).decode(), "seed":SEED, "speed":SPEED,
            "pitch_parameter":53, "target_Hz":FLAT, "sampling_Hz":sr,
            "filter":"Butterworth order 2, 68–7800 Hz, causal", "trim":0.002, "pad":PAD,
            "praat":pm.PRAAT_VERSION, "python":platform.python_version(), "os":platform.system(),
            "dependencies":{k:version(k) for k in ["espeakng-loader","numpy","scipy","praat-parselmouth"]},
            "source_sha256":{k:digest((ROOT/k).read_bytes()) for k in
                ["scripts/segments.py","scripts/phonemes.py","scripts/acoustics.py","synthesis/engine.py",
                 "docs/segment-plan.md","data/open-readings.json"]}}


def gate(m):
    issues = []
    if not .28 <= m["samples"]/sr <= 1.15:
        issues.append("duration")
    if not .10 <= m["peak"] <= .95:
        issues.append("peak")
    if m["voiced"] < 20:
        issues.append("voicing")
    if max(abs(m[k]-FLAT) for k in ["start_hz","end_hz"]) > 8:
        issues.append("pitch")
    if m["mid_pairs"] < 3:
        issues.append("formants")
    return issues


def render(plan):
    """Exactly one engine call per unique plan. Never substitute an invalid result."""
    sig, ipa = synth(plan.voice, plan.ph, SPEED)
    info = dict(voice=plan.voice, ph=plan.ph, target=plan.target, ipa=ipa, issues=[])
    if ipa.replace("ˈ","") != plan.target:
        info["issues"] = ["engine_ipa"]
        return None, info
    y = sosfilt(BAND, sig)
    nz = np.flatnonzero(abs(y) > .002)
    if not len(nz):
        return None, dict(info, issues=["silence"])
    snd = pm.Sound(np.pad(y[nz[0]:nz[-1]+1], PAD), sampling_frequency=sr)
    t, hz = voiced(snd)
    if len(hz) < 20:
        return None, dict(info, issues=["pre_voicing"], voiced=len(hz))
    m = call(snd, "To Manipulation", .005, 70, 300)
    tier = call(m, "Extract pitch tier")
    call(tier, "Remove points between", -1, snd.duration+1)
    for sec in np.linspace(t[0], t[-1], 5):
        call(tier, "Add point", float(sec), FLAT)
    call([tier,m], "Replace pitch tier")
    flat = call(m, "Get resynthesis (overlap-add)").values[0].copy()
    dt = np.minimum(snd.xs() - t[0], t[-1]-snd.xs())
    w = np.clip(dt/.010, 0, 1)
    flat = flat*w + snd.values[0]*(1-w)
    flat *= min(.85/np.max(abs(flat)), .14/np.sqrt(np.mean(flat*flat)))
    flat[:120] *= np.linspace(0, 1, 120)
    flat[-300:] *= np.linspace(1, 0, 300)
    data = io.BytesIO()
    with wave.open(data, "wb") as f:
        f.setparams((1, 2, sr, 0, "NONE", "not compressed"))
        f.writeframes(np.rint(flat*32767).astype("<i2").tobytes())
    raw = data.getvalue()
    info["sha256"] = digest(raw)
    info["metrics"] = measure(raw)
    info["issues"] = gate(info["metrics"])
    return raw, info


def features(raw):
    snd = decode(raw)
    t, _ = voiced(snd)
    y = snd.values[0, PAD[0]+round(.005*sr):PAD[0]+round(.055*sr)]
    power = abs(np.fft.rfft(y*np.hanning(len(y))))**2
    freq = np.fft.rfftfreq(len(y), 1/sr)
    hi = power[(freq >= 3000) & (freq < 8000)].sum()
    lo = power[(freq >= 80) & (freq < 3000)].sum()
    return {"high_low_dB":round(float(10*np.log10((hi+1e-20)/(lo+1e-20))), 3),
            "first_voiced_ms":round(float(1000*(t[0]-PAD[0]/sr)), 3)}


def contrasts(probes, negative=False):
    def value(name, metric):
        row = probes[name]
        return row[metric] if metric in row else row["metrics"][metric]
    checks = []
    def record(label, diff, threshold):
        checks.append(dict(test=label, measured=round(diff, 2), minimum=threshold, passed=diff>=threshold))
    for onset in "mnk":
        a, i, u = [onset+v for v in ("aui" if negative else "aiu")]
        for x in (i,u):
            record(f"{a}−{x} F1 Hz", value(a, "mid_F1_hz")-value(x,"mid_F1_hz"), 120)
        record(f"{i}−{u} F2 Hz", value(i,"mid_F2_hz")-value(u,"mid_F2_hz"), 500)
    for v in "aiu":
        record("s−m " + v + " dB", value(("m" if negative else "s")+v, "high_low_dB")-
               value("m"+v, "high_low_dB"), 6)
        record("kh−k " + v + " onset ms", value(("k" if negative else "kh")+v, "first_voiced_ms")-
               value("k"+v, "first_voiced_ms"), 15)
    return checks


def pilot():
    params = initialize()
    samples = {}
    for name in PROBES + DIAGNOSTICS:
        plan = map_reading(name+"1", "li")
        if not isinstance(plan, Plan):
            raise ValueError((name, plan))
        raw, record = render(plan)
        if raw:
            record.update(features(raw))
            dest = ROOT/"audio/probes"/(record["sha256"]+".wav")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        samples[name] = record
    quality = all(not samples[k]["issues"] for k in PROBES)
    tests = contrasts(samples) if quality else []
    negatives = contrasts(samples, True) if quality else []
    counter = []
    for sysname,x,y in [("li","ma1","mạ1"),("miyake","ma1","maq1"),("miyake","ma1","ma'1"),
                        ("miyake","ma1","ma4")]:
        p,q = (map_reading(k,sysname) for k in (x,y))
        counter.append(dict(system=sysname, inputs=[x,y], same_control=p.key==q.key, key=p.key))
    # Swapping i and u reverses F2, not necessarily their F1 distance from a.
    bad = [r for r in negatives if " F1 " not in r["test"]]
    passed = (quality and len(tests)==15 and all(r["passed"] for r in tests)
              and len(bad)==9 and not any(r["passed"] for r in bad)
              and all(r["same_control"] for r in counter))
    report = dict(parameters=params, required=PROBES, exploratory=DIAGNOSTICS, probes=samples,
                  checks=tests, negatives=bad, collisions=counter, passed=passed)
    write_json(ROOT/"reports/segment-pilot.json", report)
    print("gate", passed, "control failures", [(k,v["issues"],v["ipa"]) for k,v in samples.items() if v["issues"]])
    for r in tests:
        print(r["test"], r["measured"], r["passed"])
    return passed


if __name__ == "__main__":
    raise SystemExit(not pilot())
