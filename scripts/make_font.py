"""Rebuild the complete OFL webfont from the official Noto v2.170 archive."""
import csv
from copy import deepcopy
from io import BytesIO
from zipfile import ZipFile

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from inventory import ROOT, LIST, checked

ARCHIVE = "NotoSerifTangut-v2.170.zip"
SOURCE = "NotoSerifTangut/unhinted/ttf/NotoSerifTangut-Regular.ttf"
DIGEST = "741ef7bca66790c51c5f2efea3c291f5a82cc2e3992d9413a020aec26dbd75b1"


def compose(font, cmap, boxes):
    pen = TTGlyphPen(None)
    glyf = font["glyf"]
    for part in boxes.split():
        char, box = part.split(":")
        x, y, width, height = map(int, box.split(","))
        glyph = glyf[cmap[ord(char)]]
        if char == "𘢦":
            # In U+18D14 the enclosure has to admit two other components.
            # Narrow the left strokes and shorten the terminal hook.
            glyph = deepcopy(glyph)
            for i, (gx, gy) in enumerate(glyph.coordinates):
                if gx < 500:
                    gx = round(gx * .73)
                if i in (51, 52, 53):
                    gy = round(gy * .30)
                glyph.coordinates[i] = (gx, gy)
        sx = width / (glyph.xMax - glyph.xMin)
        sy = height / (glyph.yMax - glyph.yMin)
        glyph.draw(TransformPen(pen, (sx, 0, 0, sy, x - sx*glyph.xMin, y - sy*glyph.yMin)), glyf)
    return pen.glyph()


def main():
    with ZipFile(BytesIO(checked(ROOT / "private" / ARCHIVE, DIGEST))) as archive:
        font = TTFont(BytesIO(archive.read(SOURCE)), recalcTimestamp=False)
        license_text = archive.read("OFL.txt")
    cmap = font.getBestCmap()
    missing = {int(code[2:], 16) for code in LIST.read_text().splitlines()} - cmap.keys()
    with (ROOT / "data/composition.tsv").open(encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))[1:]
    if font["head"].unitsPerEm != 1000 or len(rows) != len(missing) or (
            {int(r[0][2:], 16) for r in rows} != missing):
        raise ValueError("Unexpected composition plan")
    for code, _, parts in rows:
        glyph = compose(font, cmap, parts)
        key = "u" + code[2:]
        font["glyf"][key] = glyph
        glyph.recalcBounds(font["glyf"])
        font["hmtx"][key] = (1000, glyph.xMin)
        font["vmtx"][key] = (976, 856-glyph.yMax)
        for table in font["cmap"].tables:
            if table.isUnicode() and table.format == 12:
                table.cmap[int(code[2:], 16)] = key
    family = "Tangut Voice Serif"
    names = {1: family, 3: "1.000;TV;TangutVoiceSerif-Regular", 4: family + " Regular",
             5: "Version 1.000", 6: "TangutVoiceSerif-Regular", 8: "Tangut Voice",
             10: "Based on Noto Serif Tangut 2.170. 32 added ideographs composed from OFL components.",
             11: "https://github.com/mangooding/tangut-voice"}
    for i, name in names.items():
        font["name"].setName(name, i, 3, 1, 0x409)
    font["name"].removeNames(nameID=7)
    font["head"].fontRevision = 1.0
    font.flavor = "woff2"
    font.save(ROOT / "assets/Tangut.woff2")
    (ROOT / "assets/OFL.txt").write_bytes(license_text)


if __name__ == "__main__":
    main()
