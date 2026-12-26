"""Release gated batches. Start a fresh Python process for each cumulative cutoff."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

if __package__ in ("", None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.segments import ROOT, PROBES, Plan, map_reading, render, initialize, digest, write_json

BATCHES = (128, 1024, 6177)
REPORT = ROOT/"reports/expansion.json"
LIB = ROOT/"audio/library"
INDEX = ROOT/"data/listening.json"


def plans(items, retained):
    controls, cells = {}, {}
    for code, values in items:
        if code in retained:
            continue
        pair = []
        for raw, name in zip(values, ("li", "miyake"), strict=True):
            p = map_reading(raw, name)
            if isinstance(p, Plan):
                if controls.setdefault(p.key, p).target != p.target:
                    raise ValueError("Ambiguous control "+p.key)
            pair.append(p)
        cells[code] = pair
    return controls, cells


def release(cutoff):
    pilot = (ROOT/"reports/segment-pilot.json").read_bytes()
    info = json.loads(pilot)
    config = initialize()
    if (not info["passed"] or any(not v["passed"] for v in info["checks"])
            or len(info["checks"]) != 15 or len(info["negatives"]) != 9
            or any(v["passed"] for v in info["negatives"])
            or any(info["probes"][p]["issues"] for p in PROBES)
            or config["source_sha256"] != info["parameters"]["source_sha256"]):
        raise ValueError("Re-run the small-sample experiment before release")
    source = json.loads((ROOT/"data/open-readings.json").read_bytes())
    original = {r["code"] for r in json.loads((ROOT/"data/readings.json").read_bytes())}
    inventory = (ROOT/"data/inventory.txt").read_text().splitlines()
    if list(source["records"]) != inventory or len(inventory) != 6177:
        raise ValueError("Inventory mismatch")
    idx = BATCHES.index(cutoff)
    records, batches = {}, []
    if idx:
        prev = json.loads(REPORT.read_bytes())
        if (prev["pilot_sha256"] != digest(pilot) or prev["batches"][-1]["cutoff"] != BATCHES[idx-1]
                or prev["script_sha256"] != digest(Path(__file__).read_bytes())):
            raise ValueError("Missing or stale preceding batch")
        records, batches = prev["controls"], prev["batches"]
    LIB.mkdir(parents=True, exist_ok=True)
    controls, cells = plans(list(source["records"].items())[:cutoff], original)
    new = sorted(controls.keys() - records.keys())
    for key in new:
        raw, result = render(controls[key])
        result["batch"] = cutoff
        if not result["issues"]:
            out = LIB/(result["sha256"]+".wav")
            if not out.exists() or digest(out.read_bytes()) != result["sha256"]:
                out.write_bytes(raw)
        records[key] = result
    approved = {k:v for k,v in records.items() if not v["issues"]}
    errors = Counter(issue for row in records.values() for issue in row["issues"])
    if not approved or len(approved) < .90*len(records):
        print("Rejected", errors, [(k,v["ipa"],v["target"]) for k,v in records.items() if v["issues"]][:8])
        write_json(ROOT/"output/failed-batch.json",records)
        raise ValueError("Unexpected rejection rate. Inspect before proceeding.")
    summary, withheld, mapping = Counter(), {}, {}
    for code, pair in cells.items():
        ok = []
        for i,p in enumerate(pair):
            if isinstance(p, str):
                ok.append(None)
                withheld.setdefault(code, {})[i] = p
            elif p.key not in approved:
                ok.append(None)
                withheld.setdefault(code, {})[i] = ",".join(records[p.key]["issues"])
            else:
                ok.append([p.key, p.losses])
        mapping[code] = ok
        summary["li"] += bool(ok[0])
        summary["miyake"] += bool(ok[1])
        summary["both"] += all(ok)
        summary["same_control"] += bool(all(ok) and ok[0][0]==ok[1][0])
        summary["playable"] += any(ok)
        summary["silent"] += not any(ok)
    summary["legacy"] = cutoff-len(cells)
    summary["playable"] += summary["legacy"]
    summary["cutoff"] = cutoff
    summary["new_controls"] = len(new)
    summary["approved_controls"] = len(approved)
    summary["unique_wavs"] = len(set(v["sha256"] for v in approved.values()))
    summary["rejected_controls"] = len(records)-len(approved)
    print(dict(summary), dict(errors), flush=True)
    batches.append(summary)
    write_json(REPORT, dict(pilot_sha256=digest(pilot), script_sha256=digest(Path(__file__).read_bytes()),
              parameters=config, batches=batches, rejected=errors, withheld=withheld, controls=records))
    if cutoff == BATCHES[-1]:
        library = {k:[v["sha256"], v["ipa"], v["metrics"]["ms"], v["metrics"]["start_hz"],
                      v["metrics"]["end_hz"]] for k,v in approved.items()}
        INDEX.write_bytes((json.dumps({"clips":library, "routes":mapping}, ensure_ascii=False,
                                      separators=(",",":"))+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cutoff", type=int, choices=BATCHES)
    release(parser.parse_args().cutoff)
