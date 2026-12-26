"""Test two fixed onset predictions on generated and legacy flat audio."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __package__ in ("", None):
    sys.path.insert(0, str(ROOT))
from scripts.legacy_segments import FLOORS, SR, SYSTEMS, digest

VOICES = ("es", "en", "de", "pl")
TESTS = {"rise_db": (1, 6), "low_db": (0, 3)}
PLAN = "docs/nasal-plan.md"
LEGACY = "data/readings.json"


def features(raw, gain_db=0):
    import numpy as np
    from scripts.acoustics import decode

    x = decode(raw).values[0] * 10**(gain_db/20)

    def frames(ms, step):
        width = round(ms * SR/1000)
        first = np.rint(np.arange(0, len(x)*1000/SR, step)*SR/1000).astype(int)
        first = first[first+width <= len(x)]
        return (first+width/2)*1000/SR, x[first[:, None]+np.arange(width)]

    t, z = frames(25, 5)
    rms = np.sqrt((z*z).mean(axis=1))
    if rms.max() <= 0:
        raise ValueError("Silent signal")
    levels = 20*np.log10(np.maximum(rms/rms.max(), 1e-15))
    ts, data = frames(10, 1)
    width = data.shape[1]
    power = abs(np.fft.rfft((data-data.mean(axis=1, keepdims=True))*np.hanning(width)))**2
    freqs = np.fft.rfftfreq(width, 1/SR)

    def band(a, b):
        return power[:, (freqs >= a) & (freqs <= b)].sum(axis=1)

    ref = band(80, 8000).max()
    low, high = band(80, 600)/ref, band(1500, 8000)/ref
    clipped = np.maximum(high, 10**(-55/10))
    out = {}
    for floor in FLOORS:
        active = t[levels >= floor]
        start, end = active[0], active[-1]
        time = ts-start
        if end-start < 180:
            out[str(floor)] = None
            continue
        lo_power = np.median(low[(time >= 20) & (time <= 60)])
        if lo_power <= 0:
            out[str(floor)] = None
            continue
        cand = np.where((time >= 30) & (time <= 145) & (high >= 10**(-35/10)))[0]
        value, moment = 0, None
        if len(cand):
            # Frame indices correspond to nominal 1 ms steps before sample rounding.
            ref_power = np.median(clipped[cand[:, None]-np.arange(10, 21)], axis=1)
            rises = 10*np.log10(clipped[cand]/ref_power)
            j = rises.argmax()
            value, moment = float(rises[j]), round(float(time[cand[j]]), 4)
        out[str(floor)] = dict(start_ms=round(float(start), 4), end_ms=round(float(end), 4),
                               low_db=round(float(10*np.log10(lo_power)), 6),
                               rise_db=round(value, 6), rise_at_ms=moment, candidates=len(cand))
    return out


def compare(pair):
    out = {}
    for key, (left, minimum) in TESTS.items():
        deltas = []
        for floor in FLOORS:
            a, b = [pair[i][str(floor)] for i in (left, 1-left)]
            if a is None or b is None:
                break
            deltas.append(round(a[key]-b[key], 6))
        state = "abstain"
        if len(deltas) == len(FLOORS):
            if min(deltas) >= minimum:
                state = "met"
            elif max(deltas) < minimum:
                state = "below"
        out[key] = dict(delta=deltas, state=state)
    return out


def evaluate(files):
    main, attenuated = [], []
    for r in files:
        data = (ROOT/r["file"]).read_bytes()
        if r["sha256"] != digest(data):
            raise ValueError("Unverified waveform")
        main.append(features(data))
        attenuated.append(features(data, -6))
    trial = compare(main)
    duplicate = compare([main[0], main[0]])
    swapped = compare(main[::-1])
    scaled = compare(attenuated)
    checks = dict(duplicate_zero=all(item["delta"] == [0]*len(FLOORS) for item in duplicate.values()),
                  swaps_rejected=all(swapped[k]["state"] == "below" for k in trial if trial[k]["state"] == "met"),
                  gain_stable=all(scaled[k]["state"] == trial[k]["state"] for k in trial))
    return dict(features=main, contrast=trial, copy=duplicate, swap=swapped,
                gain_minus_6=scaled, checks=checks)


def legacy(n, second):
    row = json.loads((ROOT/LEGACY).read_bytes())[n-1]
    items = []
    for i in (0, second):
        name = f"audio/{n:02}_{row['code']}_{SYSTEMS[i]}_flat.wav"
        clip = row["clips"][i]
        items.append(dict(file=name, voice=clip["voice"], ph=clip["ph"], ipa=clip["ipa"],
                          sha256=digest((ROOT/name).read_bytes())))
    return dict(items=items, **evaluate(items))


def pair(voice, ending):
    from scripts.segments import Plan, render
    items = []
    for onset, ph, tag in [("ŋ", "N", "ng"), ("ɡ", "g", "g")]:
        tail = "j'ow" if ending == "jow" else "'"+ending
        raw, item = render(Plan(voice, ph+tail, onset+ending, ()))
        if raw and not item["issues"]:
            item["file"] = f"audio/nasal/{voice}-{tag}-{ending}.wav"
            (ROOT/item["file"]).write_bytes(raw)
        items.append(item)
    if any(x["issues"] for x in items):
        return dict(items=items, excluded=True)
    return dict(items=items, **evaluate(items))


def score(trials):
    if any(test.get("excluded") or not all(test["checks"].values()) for test in trials):
        return None
    results = [test["contrast"]["rise_db"] for test in trials]
    if not all(r["state"] == "met" for r in results):
        return None
    return min(min(r["delta"]) for r in results)


def matched(clips):
    for k, a in clips.items():
        voice, code = k.split(":")
        if not code.startswith("N"):
            continue
        other = voice+":g"+code[1:]
        if other not in clips:
            continue
        b = clips[other]
        if a[1].startswith("ŋ") and b[1] == "ɡ"+a[1][1:]:
            yield k, other


def library():
    from collections import Counter

    index = (ROOT/"data/listening.json").read_bytes()
    old_sha = json.loads((ROOT/"reports/recheck.json").read_bytes())["index_sha256"]
    if digest(index) != old_sha:
        raise ValueError("Expected fixed first expansion")
    clips = json.loads(index)["clips"]
    trials = {}
    for k, other in matched(clips):
        items = []
        for control in (k, other):
            sha, ipa = clips[control][:2]
            items.append(dict(voice=control.split(":")[0], file=f"audio/library/{sha}.wav",
                              sha256=sha, control=control, ipa=ipa))
        trials[k] = dict(items=items, **evaluate(items))
    if not trials:
        raise ValueError("No eligible pairs")
    counts = {}
    for key in TESTS:
        counts[key] = dict(Counter(t["contrast"][key]["state"] for t in trials.values()))
        counts[key]["reverse_met"] = sum(t["swap"][key]["state"] == "met" for t in trials.values())
    return dict(index_sha256=old_sha, n=len(trials), counts=counts, pairs=trials)


def main():
    from scripts.segments import initialize, write_json

    cfg = initialize()
    (ROOT/"audio/nasal").mkdir(exist_ok=True)
    paths = (PLAN, "docs/nasal-library-plan.md", LEGACY, "scripts/nasal.py", "scripts/legacy_segments.py")
    hashes = {k:digest((ROOT/k).read_bytes()) for k in paths}
    old, null = legacy(8, 1), legacy(10, 2)
    if not all(row["delta"] == [0]*3 for row in null["contrast"].values()):
        raise ValueError("Legacy null failed")
    if not all(old["checks"].values()):
        raise ValueError("Legacy checks failed")
    calibration = {v:{c: pair(v, c) for c in "aiu"} for v in VOICES}
    scores = {v:score(calibration[v].values()) for v in VOICES}
    chosen = max((v for v in VOICES if scores[v] is not None), key=scores.get, default=None)
    target, increase = None, None
    if chosen:
        target = pair(chosen, "jow")
        s = score([target])
        baseline = old["contrast"]["rise_db"]["delta"]
        if s is not None and len(baseline) == 3:
            increase = round(s-min(baseline), 6)
    improved = increase is not None and increase >= 3
    report = dict(parameters=cfg, hashes=hashes, floors=list(FLOORS), ordering=["ŋ", "ɡ"],
                  thresholds=TESTS, legacy08=old, null10=null, calibration=calibration,
                  scores=scores, selected=chosen, target=target, increase_db=increase, enhanced=improved,
                  library=library())
    print("library", report["library"]["n"], report["library"]["counts"])
    write_json(ROOT/"reports/nasal.json", report)
    print("08", old["contrast"])
    for v, rows in calibration.items():
        print(v, scores[v], [row.get("contrast", {}).get("rise_db", {}).get("delta", [i["ipa"] for i in row["items"]]) for row in rows.values()])
    print("candidate", chosen, increase, improved, target.get("contrast") if target else None)


if __name__ == "__main__":
    main()
