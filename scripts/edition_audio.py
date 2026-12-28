"""Paired 6077 vowel models. See docs/fourth-plan.md, fixed before measurement."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.segments import ROOT, initialize, render, Plan, decode, voiced, write_json, digest

LIMITS = (4500, 5000, 5500)


def probe(onset, v):
    target = onset + v.replace('@', 'ə') + 'k'
    raw, row = render(Plan("es", onset + "'" + v + 'k', target, ()))
    if raw is None:
        return row
    path = ROOT/'audio/editions'/(onset + ('a' if v == 'a' else 'schwa') + 'k.wav')
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(raw)
    row["file"] = path.relative_to(ROOT).as_posix()
    snd = decode(raw)
    t, _ = voiced(snd)
    mid = t[(2*len(t))//5:(3*len(t)+4)//5]
    row["window_seconds"] = [float(mid[0]), float(mid[-1])]
    row["F1"] = {}
    for limit in LIMITS:
        burg = snd.to_formant_burg(.005, 5, limit, .025, 50)
        f = np.array([burg.get_value_at_time(1, float(x)) for x in mid])
        f = f[np.isfinite(f)]
        row["F1"][limit] = dict(frames=len(f), Hz=float(np.median(f)) if len(f) else None)
    return row


def compare(first, second):
    if first["issues"] or second["issues"]:
        return dict(passed=False, reason="engineering")
    deltas = []
    for limit in LIMITS:
        a, b = (s["F1"][limit] for s in (first, second))
        if min(a["frames"], b["frames"]) < 3:
            return dict(passed=False, reason="frames")
        deltas.append(a["Hz"] - b["Hz"])
    return dict(passed=min(deltas) >= 80, delta_Hz=deltas)


if __name__ == "__main__":
    setup = initialize()
    for p in ("scripts/edition_audio.py", "docs/fourth-plan.md", "reports/editions.tsv"):
        setup["source_sha256"][p] = digest((ROOT/p).read_bytes())
    setup.update(limits=LIMITS, step=.005, n=5, window=.025, preemphasis=50,
                 min_frames=3, required_Hz=80, slice="floor(2N/5):ceil(3N/5)")
    pairs = {}
    for onset in ("t", "m", "l", "tsjw"):
        a, b = (probe(onset, v) for v in ("a", "@"))
        pairs[onset] = dict(items=[a, b], observed=compare(a,b), swapped=compare(b,a),
                            copy_a=compare(a,a), copy_schwa=compare(b,b))
        print(onset, a['ipa'], b['ipa'], a['issues'], b['issues'], pairs[onset]['observed'])
    passed = all(p['observed']['passed'] and not any(p[k]['passed'] for k in
                 ('swapped','copy_a','copy_schwa')) for p in pairs.values())
    write_json(ROOT/'reports/edition-audio.json', dict(setup=setup, pairs=pairs, passed=passed))
