"""Post-echo retest on the three unmodified control profiles in docs/ld-retest.md."""
from pathlib import Path
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.recovery_probes import initialize, render, score, Plan, ROOT, OUT, digest, write_json


def main():
    report = dict(parameters=initialize(), voices={}, selected=None, hashes={
        k:digest((ROOT/k).read_bytes()) for k in ["docs/ld-retest.md","reports/recovery-probes.json",
        "scripts/recovery_probes.py","scripts/ld_retest.py"]})
    for voice in ("en","de","pl"):
        cases = {}
        for v in "eau":
            pair = {}
            for onset in ("ld","l"):
                raw,item = render(Plan(voice,onset+"'"+v,onset+v,()))
                if raw:
                    (OUT/(item["sha256"]+".wav")).write_bytes(raw)
                    item["score"],item["location_ms"] = score(raw,"ld")
                pair[onset] = item
            ok = all(not r["issues"] and r.get("score") is not None for r in pair.values())
            d = round(pair["ld"]["score"]-pair["l"]["score"],4) if ok else None
            cases[v] = dict(pair=pair, delta=d, passed=ok and d>=6,
                            reverse_passed=ok and -d>=6, copy_passed=ok and d-d>=6)
        eligible = all(r["passed"] and not r["reverse_passed"] and not r["copy_passed"]
                       for r in cases.values())
        report["voices"][voice] = dict(eligible=eligible,cases=cases)
        if eligible and not report["selected"]:
            report["selected"] = voice
        print(voice,eligible,[(r["delta"],[a["ipa"] for a in r["pair"].values()])for r in cases.values()])
    write_json(ROOT/"reports/ld-retest.json",report)


if __name__ == "__main__":
    main()
