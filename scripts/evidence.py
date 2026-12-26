"""Recheck already seen evidence only. No page is fetched unless --fetch is passed."""
import argparse
import csv
from hashlib import sha256
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
RAW = "https://raw.githubusercontent.com/"
WEST = "https://www.babelstone.co.uk/Tangut/Or_12380_{}.html"
INPUTS = {
    "1842": ("private/west-1842.html", WEST.format("1842"),
             "d1e851bf60015dfd1cb52944f55660f6e2db8562c2137f12863c9a33b5d7bf8c"),
    "3909": ("private/west-3909.html", WEST.format("3909"),
             "427dbe806f5b1bf6645bb77e4e1162aeed4d699818440833c43d916685652ca6"),
    "3911": ("private/west-3911.html", WEST.format("3911"),
             "a19e7ddc3800b19bc4723a18eccd040d074d8e346404194ba48915cd1a64b1a8"),
    "early10": ("private/evidence-early10.tsv",
                RAW + "mangooding/tangut-atlas/3c71b5020a42d712e45be0f770949ae13aecdc03/data/early10.tsv",
                "80ac1b4ad1b4f180af65a075f3e17aacfb3dd948ead2a66ff56155ac7f1d93a9"),
    "rhyme": ("synthesis/rhyme.csv", RAW + "nkay0/Tangut-rhyme-dictionaries-data/"
              "5feb1ef399041c2749a5c007f4850c6bd53a0c65/tangut%20rhyme%20dictionaries%20data.csv",
              "25f47f08ea77948503472c03b0155ca1b7e5d7c54f3da011d93cfc5a64107f95"),
}
FIELDS = ["正文夏词", "正文左注", "俄影夏词", "俄影左注"]


def read_input(key, fetch):
    name, url, digest = INPUTS[key]
    path = ROOT / name
    if not path.exists() and fetch:
        with urllib.request.urlopen(url, timeout=60) as response:
            raw = response.read()
    else:
        raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Source changed: {key}. Inspect manually before updating the record.")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return raw.decode("utf-8-sig")


class WestRows(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.rows = []
        self.row = self.cell = None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag == "td" and self.row is not None:
            self.cell = ""

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.row.append(self.cell.strip())
            self.cell = None
        elif tag == "tr":
            if self.row:
                self.rows.append(self.row)
            self.row = None


def one(rows, key):
    matches = list(rows)
    if len(matches) != 1:
        raise ValueError(f"Ambiguous or missing {key}: {len(matches)}")
    return matches[0]


def west_rows(sources, tables):
    result = []
    for source in sources:
        ms, loc = source["position"].split("·")
        r = one((r for r in tables[ms] if r[0] == loc), source["position"])
        if ms == "1842" and len(r) == 11:
            char, stein, tai, west = r[2], r[5], r[6], r[8]
        elif ms in ("3909", "3911") and len(r) == 8:
            char, stein, tai, west = r[1], "—", r[4], r[5]
        else:
            raise ValueError(f"Unexpected columns at {source['position']}")
        if (f"U+{ord(char):05X}", stein, tai, west) != tuple(
                source[k] for k in ("code", "Stein1928", "Tai", "West")):
            raise ValueError(f"Transcription drift: {source['position']}")
        result.append({**source, "group": "3910+3911" if ms == "3911" else ms,
                       "status": "不同写法，未决" if len({stein, tai, west} - {"—"}) > 1
                       else "所列写法相同，区分力未证"})
    return result


def check_palm(rows, early):
    index = list(csv.DictReader(io.StringIO(early), delimiter="\t"))
    counts = {k: 0 for k in FIELDS}
    for row in rows:
        src = one((x for x in index if x["字"] == row["x"]), row["code"])
        observed = {k: src["珠"+k].split(",") for k in FIELDS if src["珠"+k]}
        if observed != row["palm"]:
            raise ValueError(f"Location drift: {row['code']}")
        for field, items in observed.items():
            counts[field] += len(items)
    return {"sample_heads": sum(bool(x["palm"]) for x in rows), "location_counts": counts,
            "sound_pairs_read": 0, "scope": "四栏分别核位，来源可重合"}


def check_fanqie(rows, rhyme):
    table = list(csv.reader(io.StringIO(rhyme)))
    def lookup(char):
        rec = one((r for r in table[1:] if r[1] == char), char)
        if rec[2] != f"U+{ord(char):05X}":
            raise ValueError(f"Unicode discrepancy: {char}")
        return rec
    result = []
    for row in rows:
        if not row["fan"]:
            continue
        core = lookup(row["x"])
        upper, lower = map(lookup, row["fan"])
        if (core[0], core[21], core[22], core[23], core[27]+core[28]) != (
                row["seq"], row["wen"], row["rime"], str(row["tone"]), row["fan"]):
            raise ValueError(f"Rhyme data drift: {row['code']}")
        def compare(i, other):
            return core[i] == other[i] if core[i] and other[i] else None
        result.append({"code": row["code"], "fanqie": row["fan"], "seq_head_upper_lower":
                       [core[0], upper[0], lower[0]], "same_initial_group": compare(13, upper),
                       "same_rime": compare(22, lower), "same_tone": compare(23, lower),
                       "head_tone": core[23], "lower_tone": lower[23], "note": core[29]})
    return result


def blind_gate(trials, known):
    # The current batch has no independently documented holdout. Fail closed
    # on edits, rather than automatically trusting a self-reported freeze.
    for row in trials:
        group = row["留出来源组"].strip()
        if group in known or group in {"3910", "3911"}:
            raise ValueError("Seen or linked manuscript group")
        if not group or not all(row.get(k, "").strip() for k in (
                "独立性依据", "拟音版本", "预测", "允许变体", "冻结提交")):
            raise ValueError("Missing holdout provenance or prediction")
        raise ValueError("Independent custodian and frozen Git prediction require review")
    return {"eligible": 0, "denominator": 0, "rate": None,
            "excluded_groups": sorted(known), "categories": dict.fromkeys(
                ("可判", "命中", "冲突", "无区分力", "残损", "弃权"), 0)}


def audit(fetch=False):
    material = {key: read_input(key, fetch) for key in INPUTS}
    local = {name: (ROOT/"data"/name).read_bytes() for name in
             ("readings.json", "glosses.tsv", "trials.tsv")}
    rows = json.loads(local["readings.json"])
    def tsv(name):
        return csv.DictReader(io.StringIO(local[name].decode("utf-8-sig")), delimiter="\t")
    checks = west_rows(tsv("glosses.tsv"), {m: WestRows(material[m]).rows
                                           for m in ("1842", "3909", "3911")})
    expected = [(r["code"], p) for r in rows for p in r["ms"]]
    if sorted(expected) != sorted((r["code"], r["position"]) for r in checks):
        raise ValueError("Manuscript coverage mismatch")
    return {"scope": "已见材料复核，未校写本图版或原书", "retrieved": "2026-12-27 UTC+08",
            "sources": {k: {"url": u, "sha256": h} for k, (_, u, h) in INPUTS.items()},
            "local_sha256": {k: sha256(v).hexdigest() for k, v in local.items()},
            "transcriptions": checks, "palm": check_palm(rows, material["early10"]),
            "fanqie": check_fanqie(rows, material["rhyme"]),
            "cognates": {"independently_verified": 0},
            "blind": blind_gate(tsv("trials.tsv"), {c["group"] for c in checks})}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Download missing public sources")
    report = audit(parser.parse_args().fetch)
    path = ROOT / "reports/evidence.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes((json.dumps(report, ensure_ascii=False, indent=2)+"\n").encode())
    print(len(report["transcriptions"]), "glosses,", len(report["fanqie"]), "fanqie,",
          report["blind"]["eligible"], "independent trials")
