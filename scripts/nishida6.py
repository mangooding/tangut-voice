"""Check Nishida spellings and notation on the frozen fifth-round queue.

No inference of tone, IPA, or cross-system substitutions.  The author pages
are cached privately.  --fetch retrieves only missing files, pinned by SHA-256.
"""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import unicodedata
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "105rhymes": "3989869e1ebdcd9a40ca2097a345849d9f21c216536e283251d6a29110d8bfd0",
    "120929": "c8ca58b1065eaf91a76fda13db7f469d4a13049378e818f36152343e650cc0ad",
    "080614": "1e2f7b7644b819ca249cf995fe4e55b2f3ed624f0b4d52c9f2958b337588bcdb",
    "090509": "7cba25e08000d32297a33f75a46b2dc0685e7b17390456e775a955825259572c",
    "130921": "155adc711ec1728b977958711aca56db3f103bdaf91268c51f236b5455b9a738",
}
INPUT = "91a86eddbd2158baa32a5f1f54ecc38744a6f2701e1d64fa1682d05402ee04df"
# Manual letter boundaries only for the six spellings without explicit doubts.
# These are NOT a tokenizer. Numbers refer to the Nishida 1964 column.
CHECKS = {
    "𗉒": ("", "", (), "疑标保留"),
    "𗏍": ("tsh", "ị", (68,), "下点为紧张记号，送气与紧张须分开检验"),
    "𗩺": ("ʁ", "ʷɪɦ", (12, 13), "ʁ 与 ʁz 有别，合口与末尾 ɦ 均须保留"),
    "𗬽": ("r", "ǐẽ", (43,), "须保留介音和鼻化，不外推声调"),
    "𗾰": ("", "", (), "疑标保留"),
    "𘎂": ("ᴛ", "u", (1,), "不能由两个同式字指定 ᴛ 的值"),
    "𘒠": ("ʟ", "ǐʷo", (58,), "同式字的克、索两栏均与此字不同"),
    "𘝩": ("ⁿdž", "ʷɪɦ", (12, 13), "前鼻化有文献争议，仅限西田体系"),
}


def page(name, fetch):
    path = ROOT / f"private/nish6-{name}.htm"
    if not path.exists() and fetch:
        with urlopen(f"http://www.amritas.com/{name}.htm", timeout=40) as response:
            raw = response.read()
    else:
        raw = path.read_bytes()
    if sha256(raw).hexdigest() != PAGES[name]:
        raise ValueError(f"Source changed, review before use: {name}")
    if not path.exists():
        path.write_bytes(raw)
    return raw.decode("utf8")


def plain(cell):
    return unicodedata.normalize("NFC", unescape(re.sub("<[^>]+>", "", cell)).strip())


def rhymes(fetch):
    pages = {name: page(name, fetch) for name in PAGES}
    rows = re.findall(r"<tr\b.*?>(.*?)</tr>", pages["105rhymes"], re.S | re.I)
    cells = [[plain(c) for c in re.findall(r"<td\b.*?>(.*?)</td>", row, re.S | re.I)]
             for row in rows]
    if len(cells) != 107 or cells[0][2] != "Nishida 1964":
        raise ValueError("Unexpected table layout")
    # Column 0 is the General index. Nishida's index in column 5 can differ.
    return {int(row[5]): row[10].split(", ") for row in cells[2:] if row[5].isdigit()}


def table(name):
    with (ROOT / "reports" / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src, delimiter="\t"))


def code(ch):
    return f"U+{ord(ch):05X}"


def stem(s):
    return re.sub("[12]$", "", s)


def build(fetch=False):
    raw = (ROOT / "private/txg-readings.json.gz").read_bytes()
    if sha256(raw).hexdigest() != INPUT:
        raise ValueError("Unexpected Wiktionary extract")
    data = json.loads(gzip.decompress(raw))
    tables = data["systems"]
    n, m = tables["nishida"], tables["miyake"]
    queue = {r["字"]: r for r in table("silent-fifth.tsv") if r["西"] and not r["采用转写"]}
    old = {r["字"]: r for r in table("secondary-sources.tsv") if r["system"] == "nishida"}
    if set(queue) != set(CHECKS):
        raise ValueError("Unexpected Nishida queue")
    index = rhymes(fetch)
    result = []
    for ch, (prefix, suffix, numbers, note) in CHECKS.items():
        row = queue[ch]
        if not (row["code"] == code(ch) == old[ch]["code"] and
                row["西"] == n[ch] == old[ch]["raw"] and
                data["revisions"]["nishida"] == int(old[ch]["oldid"]) == 79050798):
            raise ValueError(code(ch))
        if numbers:
            if stem(n[ch]) != prefix + suffix or any("-" + suffix not in index[i] for i in numbers):
                raise ValueError(f"Check segment boundaries and rhyme references: {ch}")
        elif "?" not in n[ch]:
            raise ValueError(ch)
        peers = sorted(k for k, v in n.items() if k != ch and stem(v) == stem(n[ch]))
        others = [t for t in (tables["kychanov"], tables["sofronov"]) if ch in t]
        shared = [k for k in peers if all(stem(t.get(k, "")) == stem(t[ch]) for t in others)]
        starts = [k for k, v in n.items() if v.startswith(prefix)] if prefix else []
        counts = Counter(re.split("[aeiouy]", m[k], maxsplit=1)[0].removesuffix("w")
                         if k in m else "∅" for k in starts)
        ends = sum(stem(v).endswith(suffix) for v in n.values()) if suffix else ""
        result.append([code(ch), ch, row["来源索引"], n[ch], prefix, suffix,
                       ",".join(map(str, numbers)), len(starts) if prefix else "", ends,
                       ",".join(f"{k}={counts[k]}" for k in sorted(counts)),
                       ",".join(map(code, peers)), ",".join(map(code, shared)) if others else "—", note])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    rows = build(parser.parse_args().fetch)
    with (ROOT / "reports/nishida6.tsv").open("w", encoding="utf8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["code", "字", "来源索引", "西田原录", "字首串", "字尾串", "西田韵表候选号",
                         "同首串含本字", "同尾串含本字", "同首串三宅起首分布", "去尾数同式他字",
                         "兼合已有克索栏他字", "核对说明"])
        writer.writerows(rows)
    print(f"Checked {len(rows)} Nishida entries")


if __name__ == "__main__":
    main()
