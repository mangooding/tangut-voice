"""Test fixed hypotheses on matched legacy flat stimuli, no new synthesis."""
from hashlib import sha256
import io
import json
from pathlib import Path
import platform
import wave

ROOT = Path(__file__).resolve().parents[1]
SR = 22050
FLOORS = (-32, -28, -36)
CEILINGS = (5000, 4500, 5500)
DESIGN = {
    "08": (1, "low_periodic_ms", 15),
    "17": (1, "high_friction_ms", 20),
    "04": (2, "f2_drop_hz", 150),
    "10": (2, "null", 0),
}
SYSTEMS = ("Li", "Gong", "Miyake")


def digest(data):
    return sha256(data).hexdigest()


def measure(data):
    import numpy as np
    import parselmouth as pm

    with wave.open(io.BytesIO(data)) as f:
        if f.getparams()[:3] != (1, 2, SR):
            raise ValueError("Unexpected PCM format")
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float)/32768
    width = round(.025*SR)
    if len(x) < width or not np.any(x):
        raise ValueError("Empty input")
    # Round each frame's start independently to avoid a drifting 110-sample hop.
    offsets = np.rint(np.arange(len(x))*.005*SR).astype(int)
    offsets = offsets[offsets + width <= len(x)]
    t = (offsets + width/2)/SR
    z = x[offsets[:, None]+np.arange(width)]
    rms = np.sqrt((z*z).mean(axis=1))
    db = 20*np.log10(np.maximum(rms/rms.max(), 1e-15))
    z -= z.mean(axis=1, keepdims=True)
    ps = abs(np.fft.rfft(z*np.hanning(width)))**2
    hz = np.fft.rfftfreq(width, 1/SR)

    def band(lo, hi):
        return ps[:, (lo <= hz) & (hz <= hi)].sum(axis=1)

    def corr(lag):
        a, b = z[:, :-lag], z[:, lag:]
        return (a*b).sum(axis=1)/np.maximum(np.sqrt((a*a).sum(axis=1)*(b*b).sum(axis=1)), 1e-30)

    ac = np.max([corr(k) for k in range(int(np.ceil(SR/150)), int(SR/120)+1)], axis=0)
    total = np.maximum(band(80, 8000), 1e-30)
    low = (band(80, 600)/total >= .60) & (ac >= .65)
    high = (band(3000, 8000)/total >= .50) & (db >= -26)
    snd = pm.Sound(x, sampling_frequency=SR)
    f2 = {}
    for ceiling in CEILINGS:
        form = snd.to_formant_burg(.005, 5, ceiling, .025, 50)
        f2[ceiling] = np.array([form.get_value_at_time(2, q) for q in form.xs()])
    ft = form.xs()
    output = {}
    for floor in FLOORS:
        active = t[db >= floor]
        start, end = active[0], active[-1]
        record = dict(start_ms=round(1000*start, 3), end_ms=round(1000*end, 3),
                      low_periodic_ms=5*int(np.sum(low & (t >= start) & (t < start+.080))),
                      high_friction_ms=5*int(np.sum(high & (t >= start) & (t < start+.150))))
        mids = {}
        for cap, track in f2.items():
            vals = []
            for a, b in [(.20, .45), (.55, .75)]:
                v = track[(ft >= start+a*(end-start)) & (ft < start+b*(end-start)) & np.isfinite(track)]
                vals.append(dict(n=int(len(v)), hz=round(float(np.median(v)), 3) if len(v) >= 5 else None))
            mids[str(cap)] = vals
        output[str(floor)] = dict(**record, f2_windows=mids)
    return output


def judge(pair, metric, threshold):
    deltas = []
    for db in FLOORS:
        a, b = [p["metrics"][str(db)] for p in pair]
        if min(r["end_ms"]-r["start_ms"] for r in (a, b)) < 180:
            return "abstain", []
        if metric != "f2_drop_hz":
            deltas.append(a[metric]-b[metric])
            continue
        for cap in CEILINGS:
            early, late, refearly, reflate = [v["hz"] for r in (a, b) for v in r["f2_windows"][str(cap)]]
            if None in (early, late, refearly, reflate):
                return "abstain", []
            deltas.append(round((early-late)-(refearly-reflate), 3))
    decisions = [v >= threshold for v in deltas]
    return ("met" if all(decisions) else "below" if not any(decisions) else "abstain"), deltas


def audit():
    import numpy as np
    import parselmouth as pm

    plan = (ROOT/"docs/legacy-segments.md").read_bytes()
    source = (ROOT/"data/readings.json").read_bytes()
    rows = json.loads(source)
    pairs = {}
    for number, (right, metric, threshold) in DESIGN.items():
        row = rows[int(number)-1]
        items = []
        for i in (0, right):
            filename = f"audio/{number}_{row['code']}_{SYSTEMS[i]}_flat.wav"
            raw = (ROOT/filename).read_bytes()
            clip = row["clips"][i]
            items.append(dict(file=filename, sha256=digest(raw), raw=row["cols"][i],
                              control=clip["ph"], ipa=clip["ipa"], voice=clip["voice"],
                              metrics=measure(raw)))
        if items[0]["voice"] != items[1]["voice"]:
            raise ValueError("Voice mismatch")
        if metric == "null":
            if items[0]["control"] != items[1]["control"]:
                raise ValueError("Not a same-control pair")
            delta = {k:judge(items, k, 0)[1] for k in ("low_periodic_ms", "high_friction_ms", "f2_drop_hz")}
            verdict = "null_ok" if all(v and not any(v) for v in delta.values()) else "null_failed"
        else:
            verdict, delta = judge(items, metric, threshold)
        pairs[number] = dict(metric=metric, threshold=threshold, verdict=verdict,
                             delta=delta, items=items)
    return dict(plan_sha256=digest(plan), script_sha256=digest(Path(__file__).read_bytes()),
                input_sha256=digest(source), python=platform.python_version(),
                numpy=np.__version__, parselmouth=pm.__version__, praat=pm.PRAAT_VERSION,
                sr=SR, floors_db=FLOORS, ceilings_hz=CEILINGS, pairs=pairs)


if __name__ == "__main__":
    report = audit()
    (ROOT/"reports/legacy-segments.json").write_bytes((json.dumps(report, ensure_ascii=False, indent=2)+"\n").encode())
    for k, v in report["pairs"].items():
        print(k, v["verdict"], v["delta"])
    if report["pairs"]["10"]["verdict"] != "null_ok":
        raise SystemExit("Same-control validation failed")
