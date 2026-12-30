"""Match nine original Sofronov spellings against Miyake's two 1968 columns.

The search key omits an explicitly reviewed initial and a possible w, e.g.
ld + w + ê. A spelling match does not assign any character to a rhyme.
Run from the repository root. See docs/sofronov6.md for the pinned inputs.
"""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
from io import StringIO
import json
from unicodedata import normalize

from miyake5 import check, get
from secondary_sources import EXPECTED, ROOT, SOURCE, code, stem

WORKBOOK = "http://www.amritas.com/105rhymes.xls"
DIGEST = "6508d5acf6933c2056d6ab4321864fdcf41f8d8cf5429aa49bca546bd13c5938"
# Split points only, not IPA or onset reconstructions.
PARTS = {
    "𗏧": ("ꞏ", ""), "𗤗": ("z̀", "w"), "𗫘": ("ng", ""),
    "𗫝": ("ld", "w"), "𗭰": ("z̀", "w"), "𘀱": ("z̀", ""),
    "𘅦": ("n", ""), "𘑃": ("lh", ""), "𘒠": ("z̀", ""),
}


def build(fetch=False):
    import xlrd

    check(xlrd.__version__ == "2.0.2", "Use xlrd==2.0.2")
    raw = (ROOT / SOURCE).read_bytes()
    check(sha256(raw).hexdigest() == EXPECTED, SOURCE)
    systems = json.loads(gzip.decompress(raw))["systems"]
    readings = systems["sofronov"]
    with (ROOT / "reports/silent-fifth.tsv").open(encoding="utf-8-sig") as f:
        batch = [r for r in csv.DictReader(f, delimiter="\t") if r["索"]]
    check(len(batch) == 9 and {r["字"] for r in batch} == PARTS.keys(), "batch")
    book = get(ROOT / "private/sof6-105rhymes.xls", WORKBOOK, DIGEST, fetch)
    sheet = xlrd.open_workbook(file_contents=book).sheet_by_index(0)
    check(sheet.cell_value(0, 17) == "Sofronov 1968" and
          sheet.row_values(1)[18:20] == ["*early", "*late"], "columns")
    check([sheet.cell_value(i, 0) for i in range(2, sheet.nrows)] ==
          list(range(1, 106)), "rhyme order")

    def matches(key, col):
        target = normalize("NFC", "-" + key)
        return ",".join(str(i - 1) for i in range(2, sheet.nrows)
                        if normalize("NFC", sheet.cell_value(i, col)) == target)

    out = StringIO()
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerow("code 字 来源索引 索原串 词首 另列w 比较串 早列同串韵号 晚列同串韵号".split())
    for row in batch:
        ch = row["字"]
        value = readings[ch]
        onset, w = PARTS[ch]
        check(code(ch) == row["code"] and value == row["索"] and
              value.startswith(onset + w), ch)
        key = stem(value)[len(onset + w):]
        writer.writerow([code(ch), ch, row["来源索引"], value, onset, w, key,
                         matches(key, 18) or "-", matches(key, 19) or "-"])

    # A counterexample to treating the comparison as a deterministic conversion.
    k = systems["kychanov"]
    others = Counter(k.get(ch, "")[:1] for ch, v in readings.items() if v.startswith("z̀"))
    bare = sum(v.startswith("z") and not v.startswith("z̀") for v in readings.values())
    check(others == {"ź": 158, "l": 12, "z": 2, "": 7} and bare == 3, "z forms")
    check(readings["𗋽"] == "z̀i̭ẹ2", "water")
    return out.getvalue().encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Fetch missing pinned XLS.")
    parser.add_argument("--check", action="store_true", help="Verify without rewriting the TSV.")
    args = parser.parse_args()
    data = build(args.fetch)
    dest = ROOT / "reports/sofronov6.tsv"
    if args.check:
        check(data == dest.read_bytes(), dest.name)
    else:
        dest.write_bytes(data)
    print(f"{dest.name}: 9 spellings, 105 rhymes, {sha256(data).hexdigest()}")
