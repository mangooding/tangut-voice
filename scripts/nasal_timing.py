"""Follow-up after inspecting the onset results. This does not revise the old test."""
from io import BytesIO
from pathlib import Path
import sys
import wave

if __package__ in ("", None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.nasal import ROOT, digest, FLOORS, SR, features

PAIRS = [(a, b, tail) for a, b, tails in [("ŋ","ɡ","eiuə"),("m","b","e"),("n","d","e")] for tail in tails]
CODES = {"ŋ":"N", "ɡ":"g", "ə":"@"}


def timing(left, right):
    delta = []
    for db in FLOORS:
        x, y = (r[str(db)] for r in (left, right))
        if not x or not y or None in (x["rise_at_ms"], y["rise_at_ms"]):
            break
        delta.append(round(x["rise_at_ms"]-y["rise_at_ms"], 4))
    status = "abstain"
    if len(delta) == 3:
        if min(delta) >= 20:
            status = "met"
        elif max(delta) < 20:
            status = "below"
    return dict(delta_ms=delta, status=status)


def delay(raw):
    buf = BytesIO()
    with wave.open(BytesIO(raw)) as src, wave.open(buf, "wb") as dst:
        dst.setparams(src.getparams())
        dst.writeframes(bytes(2*round(SR*.030))+src.readframes(src.getnframes()))
    return buf.getvalue()


def evaluate(raw):
    a, b = map(features, raw)
    actual = timing(a,b)
    reverse, copy = timing(b,a), timing(a,a)
    down = timing(*(features(x,-6) for x in raw))
    if (actual["status"] == "met" and reverse["status"] != "below"
            or down["status"] != actual["status"] or copy["delta_ms"] != [0, 0, 0]):
        actual["status"] = "abstain"
    return dict(features=[a,b], result=actual, reverse=reverse, copy=copy, gain_minus_6=down)


def main():
    from scripts.segments import initialize, write_json, render, Plan
    cfg = initialize()
    hashes = {k:digest((ROOT/k).read_bytes()) for k in
              ("docs/nasal-timing-plan.md","scripts/nasal.py","scripts/nasal_timing.py","reports/nasal.json")}
    results, check = {}, {}
    for left, right, ending in PAIRS:
        pair, waves = [], []
        for initial in [left, right]:
            ph = CODES.get(initial, initial)+"j'"+CODES.get(ending, ending)
            raw, r = render(Plan("es", ph, initial+"j"+ending, ()))
            if raw and not r["issues"]:
                r["file"] = "audio/nasal/"+r["sha256"]+".wav"
                (ROOT/r["file"]).write_bytes(raw)
                waves.append(raw)
            pair.append(r)
        out = evaluate(waves) if len(waves)==2 else {"result":{"status":"abstain"}}
        if left=="ŋ" and ending=="e" and len(waves)==2:
            g = features(waves[1])
            check = dict(identical=timing(g,g), delayed=timing(g,features(delay(waves[1]))))
        key = left+"/"+right+"-j"+ending
        results[key] = dict(items=pair, **out)
        print(key, out["result"])
    negative = all(len(c["delta_ms"])==3 and max(map(abs,c["delta_ms"]))<=2 for c in check.values()) and bool(check)
    passed = negative and all(v["result"]["status"]=="met" for k,v in results.items() if k.startswith("ŋ"))
    print("controls", check, "timing", passed)
    write_json(ROOT/"reports/nasal-timing.json", dict(parameters=cfg, hashes=hashes,
        pairs=results, controls=check, controls_ok=negative, all_four_met=passed))


if __name__ == "__main__":
    main()
