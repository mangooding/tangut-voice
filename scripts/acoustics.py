"""Measure the delivered PCM files and add a falsifiable single-syllable F0 control."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import platform
import wave

import numpy as np
import parselmouth as pm
from parselmouth.praat import call

ROOT = Path(__file__).resolve().parents[1]
RATE = 22050
PITCH = (.005, 70, 300)
BURG = (.005, 5, 5000, .025, 50)
HL = [172, 165, 145, 121, 105]
SYSTEMS = ("Li", "Gong", "Miyake")
MODES = ("demo", "flat", "candidate")


def digest(raw):
    return sha256(raw).hexdigest()


def decode(raw):
    with wave.open(io.BytesIO(raw)) as wav:
        if wav.getparams()[:3] != (1, 2, RATE):
            raise ValueError("Expected 22050 Hz mono PCM16")
        samples = np.frombuffer(wav.readframes(wav.getnframes()), "<i2")
        if len(samples) != wav.getnframes():
            raise ValueError("Truncated audio")
        return pm.Sound(samples / 32768., sampling_frequency=RATE)


def voiced(snd):
    p = snd.to_pitch(*PITCH)
    hz = p.selected_array["frequency"]
    pos = hz > 0
    return p.xs()[pos], hz[pos]


def falling(raw):
    snd = decode(raw)
    t, hz = voiced(snd)
    if len(hz) < 23:
        raise ValueError("Too few voiced frames for resynthesis")
    manip = call(snd, "To Manipulation", *PITCH)
    tier = call(manip, "Extract pitch tier")
    call(tier, "Remove points between", -1, snd.duration + 1)
    for sec, target in zip(np.linspace(t[0], t[-1], len(HL)), HL):
        call(tier, "Add point", float(sec), target)
    call([tier, manip], "Replace pitch tier")
    y = call(manip, "Get resynthesis (overlap-add)").values[0].copy()
    if len(y) != snd.n_samples:
        raise ValueError("Changed sample count")
    # Keep the edges, including any unvoiced onset. Crossfade over 10 ms.
    dt = np.minimum(snd.xs() - t[0], t[-1] - snd.xs())
    w = np.clip(dt / .010, 0, 1)
    y = y*w + snd.values[0]*(1-w)
    y *= min(1., .90 / np.max(np.abs(y)))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(np.rint(y*32768).astype("<i2").tobytes())
    return buf.getvalue()


def measure(raw):
    snd = decode(raw)
    t, hz = voiced(snd)
    n = len(hz)//5
    if not n:
        raise ValueError("No usable voiced region")
    start, end = (round(float(np.median(part)), 2) for part in [hz[:n], hz[-n:]])
    form = snd.to_formant_burg(*BURG)
    middle = t[2*n:len(t)-2*n]
    pairs = np.array([[form.get_value_at_time(i, time) for i in (1, 2)] for time in middle])
    pairs = pairs[np.isfinite(pairs).all(axis=1)]
    f1, f2 = np.median(pairs, axis=0).round(1).tolist() if len(pairs) else (None, None)
    return dict(samples=snd.n_samples, ms=round(1000*snd.duration), voiced=len(hz),
                start_hz=start, end_hz=end, mid_F1_hz=f1, mid_F2_hz=f2,
                mid_pairs=len(pairs), VOT_ms=None,
                peak=round(float(np.max(np.abs(snd.values))), 6))


def verdict(m, mode, tone, reference_samples):
    a, b = m["start_hz"], m["end_hz"]
    issues = []
    if m["samples"] != reference_samples or not .32 < m["ms"]/1000 < 1:
        issues.append("duration")
    if not 0 < m["peak"] < .999:
        issues.append("peak")
    if m["voiced"] < 23:
        issues.append("voicing")
    if mode == "demo":
        ok = abs(a-b) < 15 if tone == 1 else b-a > 20
    elif mode == "flat" or tone == 2:
        ok = max(abs(a-135), abs(b-135)) <= 8
    else:
        ok = a > 145 and b < 125 and a-b >= 25
    if not ok:
        issues.append("pitch")
    return ",".join(issues) or "ok"


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")


def main():
    readings = (ROOT/"data/readings.json").read_bytes()
    items = json.loads(readings)
    folder = ROOT/"audio/candidate"
    folder.mkdir(exist_ok=True)
    out = ROOT/"reports"
    out.mkdir(exist_ok=True)
    catalog, measurements, generated, rows = {}, {}, {}, []
    for r in items:
        tone = r["tone"]
        if tone not in (1, 2):
            raise ValueError("Unmapped tone class")
        for i, system in enumerate(SYSTEMS):
            clip = r["clips"][i]
            key = f"{r['n']:02d}_{r['code']}_{system}"
            normal = ROOT/f"audio/{key}.wav"
            flat = ROOT/f"audio/{key}_flat.wav"
            raw = flat.read_bytes()
            src = digest(raw)
            if tone == 1 and src not in generated:
                rendered = falling(raw)
                path = folder/f"hl-{digest(rendered)[:20]}.wav"
                if path.exists() and path.read_bytes() != rendered:
                    raise ValueError("Filename collision")
                path.write_bytes(rendered)
                generated[src] = path
            chosen = generated[src] if tone == 1 else flat
            ref = decode(raw).n_samples
            for mode, p in zip(MODES, (normal, flat, chosen)):
                rel = p.relative_to(ROOT).as_posix()
                data = p.read_bytes()
                sha = digest(data)
                if sha not in measurements:
                    measurements[sha] = measure(data)
                m = measurements[sha]
                check = verdict(m, mode, tone, ref)
                f = [round(m[k]) for k in ("start_hz", "end_hz")]
                if mode == "candidate":
                    catalog[key] = dict(file=rel, f=f, ms=m["ms"], sha256=sha)
                rows.append(dict(key=key, tone=tone, system=system, reading=r["cols"][i],
                                 voice=clip["voice"], control=clip["ph"], engine_ipa=clip["ipa"],
                                 mode=mode, file=rel, flat_sha256=src, sha256=sha, **m, check=check))
    with (out/"acoustics.tsv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    failed = [f"{r['key']}/{r['mode']}/{r['check']}" for r in rows if r["check"] != "ok"]
    summary = dict(python=platform.python_version(), numpy=np.__version__, parselmouth=pm.__version__,
                   praat=pm.PRAAT_VERSION, readings_sha256=digest(readings), sample_rate=RATE,
                   contour_HL_hz=HL, contour_M_hz=135, pitch_step_s_floor_hz_ceiling_hz=PITCH,
                   burg_step_s_count_ceiling_hz_window_s_preemphasis_hz=BURG, routes=len(rows),
                   unique_pcm_files=len(measurements), new_HL_files=len(generated),
                   missing_formants=sum(not r["mid_pairs"] for r in rows),
                   VOT_measured=0, failures=failed)
    for mode in MODES:
        for tone in (1, 2):
            subset = [r for r in rows if r["mode"] == mode and r["tone"] == tone]
            unique = {r["sha256"]:r for r in subset}.values()
            summary[f"{mode}_{tone}"] = dict(
                routes=len(subset), unique=len(unique),
                start_hz_range=[min(r["start_hz"] for r in unique), max(r["start_hz"] for r in unique)],
                end_hz_range=[min(r["end_hz"] for r in unique), max(r["end_hz"] for r in unique)])
    write_json(out/"acoustics.json", summary)
    print(summary)
    if failed or len(catalog) != 60:
        raise SystemExit("Control checks failed; catalog not updated")
    write_json(ROOT/"data/candidate.json", catalog)


if __name__ == "__main__":
    main()
