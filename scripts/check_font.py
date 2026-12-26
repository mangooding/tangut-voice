"""Audit actual nonempty glyphs for each pinned inventory entry."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from io import BytesIO
import subprocess
from zipfile import ZipFile

import fontTools
from fontTools.ttLib import TTFont
from inventory import ROOT, LIST, REF, DIGEST, checked
from make_font import ARCHIVE, SOURCE, DIGEST as ZIP_SHA

LIST_SHA = "b1502ddd5addaac5f95630c87731a73bdd507e5efb369613a86d47548b942961"


def audit(raw, codes):
    font = TTFont(BytesIO(raw))
    cmap, glyf = font.getBestCmap(), font["glyf"]
    seen, missing, records = {}, [], []
    for code in codes:
        point = int(code[2:], 16)
        name = cmap.get(point)
        reason = ""
        if not name or name == ".notdef":
            reason = "missing"
        elif not glyf[name].numberOfContours or glyf[name].xMin >= glyf[name].xMax or (
                glyf[name].yMin >= glyf[name].yMax or font["hmtx"][name][0] <= 0):
            reason = "empty"
        elif name in seen:
            reason = "shared with " + seen[name]
        if reason:
            missing.append(code)
        seen[name] = code
        records.append([code, chr(point), name or "", reason or "ok"])
    names = font["name"].getDebugName
    return dict(family=names(1), version=names(5), copyright=names(0), license=names(13),
                sha256=sha256(raw).hexdigest(), cmap=len(cmap), expected=len(codes),
                covered=len(codes)-len(missing), missing=missing), records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", help="Compare handoff and official TTF")
    args = parser.parse_args()
    codes = checked(LIST, LIST_SHA).decode("ascii").splitlines()
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    if args.history:
        previous = subprocess.check_output(["git", "show", "72de0b6:assets/Tangut.woff2"], cwd=ROOT)
        with ZipFile(BytesIO(checked(ROOT / "private" / ARCHIVE, ZIP_SHA))) as z:
            historic = {k: audit(raw, codes)[0] for k, raw in
                        [("handoff", previous), ("upstream", z.read(SOURCE))]}
        (out/"font-history.json").write_bytes((json.dumps(historic, indent=2)+"\n").encode())
    report, records = audit((ROOT / "assets/Tangut.woff2").read_bytes(), codes)
    report.update(atlas_commit=REF, source_sha256=DIGEST, inventory_sha256=LIST_SHA,
                  fonttools=fontTools.__version__)
    (out/"font.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())
    for filename, rows in [("coverage", records), ("missing", [r for r in records if r[3] != "ok"])]:
        (out/f"{filename}.tsv").write_bytes(("code\tcharacter\tglyph\tstatus\n" +
            "".join("\t".join(r)+"\n" for r in rows)).encode())
    print(report["family"], report["covered"], "/", len(codes), report["missing"][:12])
    raise SystemExit(bool(report["missing"]))


if __name__ == "__main__":
    main()
