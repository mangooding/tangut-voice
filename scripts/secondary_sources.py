"""Audit original spellings in the 28-head post-expansion research queue.

The only external input is the fixed English Wiktionary extraction. Reuse the
historical first review, not the evolving public list of still-silent heads.
No substitutions, IPA output, or permission to publish a new reading follow
from the comparison counts.
"""
import csv
import gzip
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
from collections import Counter
import unicodedata as ud

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "private/txg-readings.json.gz"
EXPECTED = "91a86eddbd2158baa32a5f1f54ecc38744a6f2701e1d64fa1682d05402ee04df"
REV = dict(kychanov=79050795, nishida=79050798, sofronov=79050799)
PREFIXES = {"nishida": ("ᴛ", "tsh", "ʟ"), "sofronov": ("z̀", "ld", "lh", "ph", "tsh"),
            "kychanov": ("śi̯", "źi̯")}


def stem(raw):
    # Only one trailing class digit on these three systems can be ignored.
    return re.sub(r"[12]$", "", raw)


def code(ch):
    return f"U+{ord(ch):05X}"


def build():
    raw = (ROOT / SOURCE).read_bytes()
    data = json.loads(gzip.decompress(raw))
    review_bytes = (ROOT / "reports/recheck.json").read_bytes()
    review = json.loads(review_bytes)
    if sha256(raw).hexdigest() != EXPECTED or review["source_sha256"] != EXPECTED:
        raise ValueError("unexpected Wiktionary input")
    if any(data["revisions"][k] != v for k, v in REV.items()):
        raise ValueError("revision mismatch")
    tables = data["systems"]
    pending = {k: v["forms"] for k, v in review["supplementary_review"].items()
               if v["state"] == "unmodelled"}
    if len(pending) != 28 or not set(pending) <= set(review["silent"]):
        raise ValueError("check the original review set")
    out = StringIO()
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerow(["code", "字", "system", "oldid", "raw", "question_mark",
                     "exact_peers", "peers_without_final_digit", "extra_nfc_peers",
                     "peer_pairs_Li_Miyake_counts", "peer_codes"])
    intersections = {}
    for key, original in sorted(pending.items()):
        target = chr(int(key[2:], 16))
        values = {k: tables[k][target] for k in REV if target in tables[k]}
        if values != original:
            raise ValueError(f"{key} does not match the archived open source")
        groups = []
        for system, spelling in values.items():
            rest = {c: text for c, text in tables[system].items() if c != target}
            peers = sorted(c for c, text in rest.items() if stem(text) == stem(spelling))
            groups.append(set(peers))
            nfc = [c for c, text in rest.items()
                   if ud.normalize("NFC", stem(text)) == ud.normalize("NFC", stem(spelling))]
            pairs = Counter((tables["li_fanwen"].get(c, "∅"), tables["miyake"].get(c, "∅"))
                            for c in peers)
            writer.writerow([key, target, system, REV[system], spelling, int("?" in spelling),
                             sum(rest[c] == spelling for c in peers), len(peers), len(nfc)-len(peers),
                             " | ".join(f"{a} / {b} × {n}" for (a, b), n in pairs.most_common()),
                             " ".join(map(code, peers))])
        if len(groups) > 1:
            intersections[key] = {code(c): {k: v.get(c) for k, v in tables.items()}
                                  for c in sorted(set.intersection(*groups))}
    counts = {}
    for system, prefixes in PREFIXES.items():
        for prefix in prefixes:
            hits = [c for c, text in tables[system].items() if text.startswith(prefix)]
            # This is a comparison of strings only. Keep '?' separate, do not invent an onset.
            others = [tables["miyake"].get(c, "∅") for c in hits]
            onset = Counter(re.split("[aeiouy]", s, maxsplit=1)[0].removesuffix("w")
                            for s in others)
            counts[system + "/" + prefix] = dict(total=len(hits), miyake=onset)
    tsv = out.getvalue().encode("utf-8")
    info = dict(source=data["source"], revisions=data["revisions"], source_sha256=EXPECTED,
                first_review_sha256=sha256(review_bytes).hexdigest(),
                script_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                tsv_sha256=sha256(tsv).hexdigest(), heads=len(pending),
                forms=sum(map(len, pending.values())),
                questioned=sum(any("?" in text for text in f.values()) for f in pending.values()),
                common_peers=intersections, prefixes=counts)
    return tsv, (json.dumps(info, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    table, counts = build()
    (ROOT / "reports/secondary-sources.tsv").write_bytes(table)
    (ROOT / "reports/secondary-sources.json").write_bytes(counts)
