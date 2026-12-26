"""Second pass. Keep all first-pass rejections. Never change a target to match the engine."""
import gzip
import json
import sys
from pathlib import Path

if __package__ in ("", None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.expand import ROOT, REPORT, LIB, INDEX, initialize, render, Plan, write_json, digest
from scripts.catalog import INPUTS

# Explicit, small, source-labelled set. No assumption that unrelated systems
# use each other's grade, phonation, or tone conventions.
DIRECT = {
    "U+17070": ("nishida", "nɨ", "pl:n'y"),
    "U+17209": ("kychanov", "ni", "es:n'i"),
    "U+17C36": ("sofronov", "lwa", "es:lw'a"),
    "U+18566": ("nishida", "wa", "es:w'a"),
    "U+18659": ("nishida", "li", "es:l'i"),
}


def main():
    params = initialize()
    report = json.loads(REPORT.read_bytes())
    if params["source_sha256"] != report["parameters"]["source_sha256"]:
        raise ValueError("Changed research inputs")
    base = json.loads(INDEX.read_bytes())
    originals = json.loads((ROOT/"data/open-readings.json").read_bytes())["records"]
    if "other" in base:
        raise ValueError("Rebuild the three clean batches before the second pass")
    from scripts.phonemes import map_reading
    edits = {}
    for key,row in sorted(report["controls"].items()):
        if not row["issues"]:
            continue
        if not (row["issues"] == ["engine_ipa"] and key.startswith("en:rj'") and
                row["target"].startswith("ɹj")):
            continue
        p = Plan("en", "r-"+row["ph"][1:], row["target"], ("r_start","rhotic"))
        raw, edit = render(p)
        edits[key] = edit
        if edit["issues"]:
            continue
        (LIB/(edit["sha256"]+".wav")).write_bytes(raw)
        m = edit["metrics"]
        base["clips"][p.key] = [edit["sha256"],edit["ipa"],m["ms"],m["start_hz"],m["end_hz"]]
        edit["recovered"] = []
        for code, sides in report["withheld"].items():
            if sides.get("0") != "engine_ipa":
                continue
            old = map_reading(originals[code][0], "li")
            if old.key == key:
                base["routes"][code][0] = [p.key,old.losses]
                edit["recovered"].append(code)

    wiki = "private/txg-readings.json.gz"
    data = (ROOT/wiki).read_bytes()
    if digest(data) != INPUTS[wiki][1]:
        raise ValueError("Unexpected source")
    d = json.loads(gzip.decompress(data))
    audit = {}
    extra = base["other"] = {}
    for code, pair in base["routes"].items():
        if any(pair):
            continue
        char = chr(int(code[2:],16))
        forms = {k: d["systems"][k][char] for k in ("nishida", "kychanov", "sofronov")
                 if char in d["systems"][k]}
        if not forms:
            continue
        audit[code] = {"forms": forms, "state":"unmodelled"}
        if code not in DIRECT:
            continue
        scheme, text, key = DIRECT[code]
        if (forms[scheme] != text or base["clips"][key][1].replace("ˈ","") != text
                or report["controls"][key]["issues"]):
            raise ValueError(f"Review direct match {code}")
        extra[code] = [scheme, text, key, d["revisions"][scheme]]
        audit[code]["state"] = "literal_match"
    if set(extra) != set(DIRECT):
        raise ValueError("New coverage, review supplemental list")
    routes = list(base["routes"].values())
    totals = dict(legacy=20, li=sum(bool(x) for x,y in routes), miyake=sum(bool(y) for x,y in routes),
                  both=sum(bool(x and y) for x,y in routes),
                  shared=sum(bool(x and y and x[0]==y[0]) for x,y in routes),
                  supplemental=len(extra), waves=len(base["clips"]),
                  playable=20+sum(any(pair) for pair in routes)+len(extra))
    silent = [k for k,v in base["routes"].items() if not any(v) and k not in extra]
    if totals["playable"]+len(silent) != 6177:
        raise ValueError("Coverage mismatch")
    INDEX.write_bytes((json.dumps(base,ensure_ascii=False,separators=(",",":"))+"\n").encode())
    write_json(ROOT/"reports/recheck.json", dict(script_sha256=digest(Path(__file__).read_bytes()),
        first_pass_sha256=digest(REPORT.read_bytes()), parameters=params, reruns=edits,
        supplementary_review=audit, source=d["source"], revisions=d["revisions"],
        source_sha256=digest(data), totals=totals, silent=silent, index_sha256=digest(INDEX.read_bytes())))
    print(totals,"silent",len(silent),"reruns",[(k,v["issues"]) for k,v in edits.items()])


if __name__ == "__main__":
    main()
