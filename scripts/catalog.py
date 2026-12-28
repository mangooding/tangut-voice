"""Build local research records and a separate CC BY-SA-only projection."""
import csv
import gzip
import json
import re
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

if __package__:
    from .inventory import ROOT, LIST, checked
else:
    from inventory import ROOT, LIST, checked

BASE = "https://raw.githubusercontent.com/"
MK = BASE + "mkpoli/tangut-input/0d10b6020a7020000a53ee22b55c7eda646755f8/"
NK = BASE + "nkay0/Tangut-rhyme-dictionaries-data/5feb1ef399041c2749a5c007f4850c6bd53a0c65/"
INPUTS = {
    "synthesis/entries.json.gz": [MK+"app/data/tangut-entries.json.gz",
        "d5136f5dafad472d1e372aa569fb1097875d294d38f2b8c6eafc45c7e8eeb3cd", "mixed; internal only"],
    "synthesis/rhyme.csv": [NK+"tangut%20rhyme%20dictionaries%20data.csv",
        "25f47f08ea77948503472c03b0155ca1b7e5d7c54f3da011d93cfc5a64107f95", "no bulk grant found"],
    "private/txg-readings.json.gz": [MK+"data/wiktionary/txg-readings.json.gz",
        "91a86eddbd2158baa32a5f1f54ecc38744a6f2701e1d64fa1682d05402ee04df", "CC BY-SA 4.0"],
}
KEYS = ("li_fanwen", "gong_huangcheng", "miyake")
OPEN = (KEYS[0], KEYS[2])


def dump(path, data, pretty=False):
    params = dict(indent=2) if pretty else dict(separators=(",", ":"))
    (ROOT/path).write_bytes((json.dumps(data, ensure_ascii=False, **params)+"\n").encode())


def classify(value, system):
    if value is None:
        return {"raw": None, "state": "no_record"}
    state = ("empty" if not value else "uncertain" if re.search(r'[?<>]|^-+$', value) else "recorded")
    out = {"raw": value, "state": state, "tone_class": None, "grade": None, "tone_value": None}
    if value and system == "miyake":
        out["final_digit"] = value[-1] if value[-1].isdigit() else None
        # With <sub>?</sub> the flattened suffix came from a superscript.
        # A '?' in the segment alone does not invalidate an explicit grade.
        if re.fullmatch(r"[^<>]+[1-4]", value):
            out["grade"] = int(value[-1])
    elif value and value[-1] in "12":
        out["tone_class"] = int(value[-1])
    return out


def collect_rhymes(rows, codes):
    by_code, exceptions = defaultdict(list), []
    for line, row in enumerate(rows, 2):
        seq, char, code, variant = row[:4]
        actual = f"U+{ord(char):05X}"
        issue = ("code_empty" if not code else "code_mismatch" if code != actual else
                 "out_of_scope" if actual not in codes else None)
        if issue:
            exceptions.append([seq, actual, code, issue])
        entry = dict(csv_line=line, seq=seq, code_raw=code, variant_of_raw=variant,
                     dictionary_ids=row[4:11], wenhai=row[21], rhyme=row[22], tone_raw=row[23],
                     tone_class=int(row[23]) if row[23] in ("1", "2") else None, grade=None,
                     fanqie=row[27:30], status=issue or "exact")
        by_code[actual].append(entry)
    return by_code, exceptions


def build():
    codes = checked(LIST, "b1502ddd5addaac5f95630c87731a73bdd507e5efb369613a86d47548b942961").decode().splitlines()
    coded = set(codes)
    entries, rhy, wiki = [checked(ROOT/k, v[1]) for k, v in INPUTS.items()]
    ds = json.loads(gzip.decompress(entries))
    wiki = json.loads(gzip.decompress(wiki))
    if ds["systems"][:4] != [KEYS[0], KEYS[1], "gong_xun_202411", KEYS[2]]:
        raise ValueError("Unrecognized column order")
    by_char = defaultdict(list)
    for index, row in enumerate(ds["rows"]):
        if f"U+{ord(row[0]):05X}" not in coded:
            raise ValueError("Unmatched reading")
        by_char[row[0]].append((index, row[7]))
    reader = csv.reader(rhy.decode("utf-8-sig").splitlines())
    header = next(reader)
    rhymes, differences = collect_rhymes(reader, coded)
    coll, public, counts, statuses = [], {}, Counter(), defaultdict(Counter)
    wiki_fields = wiki["systems"]
    for code in codes:
        x = chr(int(code[2:], 16))
        raw = by_char[x]
        readings = []
        pair = [wiki_fields[k].get(x) for k in OPEN]
        public[code] = pair
        for i, col in enumerate(pair):
            if col:
                counts["public_" + OPEN[i]] += 1
            if col and not raw:
                differences.append(["", code, "", "wiki_only_" + OPEN[i]])
        for index, phon in raw:
            for col, j in zip(pair, (0, 3)):
                if (col or "") != phon[j]:
                    raise ValueError(f"Source conflict {code} {j}")
            item = {k: classify(phon[j], k) for k, j in zip(KEYS, (0, 1, 3))}
            for k, v in item.items():
                statuses[k][v["state"]] += 1
            readings.append(dict(entry_index=index, readings=item))
        if not raw:
            for k in KEYS:
                statuses[k]["no_record"] += 1
        refs = rhymes.get(code, [])
        accepted = [r for r in refs if r["status"] == "exact"]
        if len(refs) > 1:
            counts["multiple_rhyme_candidates"] += 1
            differences.append([",".join(r["seq"] for r in refs), code, "", "multiple_candidates"])
        if not accepted:
            differences.append(["", code, "", "no_verified_rhyme"])
        for ref in accepted:
            for rec in readings:
                for k in KEYS[:2]:
                    tone = rec["readings"][k].get("tone_class")
                    if tone and ref["tone_class"] and ref["tone_class"] != tone:
                        differences.append([ref["seq"], code, "", "tone_review_"+k])
        counts["entries_matched"] += bool(raw)
        counts["verified_rhyme_heads"] += bool(accepted)
        counts["verified_rhyme_rows"] += len(accepted)
        counts["no_open_readings"] += not any(pair)
        coll.append(dict(code=code, char=x, entries=readings, wiki_pair=pair, rhyme_candidates=refs))
    public_info = dict(source=wiki["source"], revisions={k:wiki["revisions"][k] for k in OPEN},
                       order=list(OPEN), records=public)
    # Local-only full readings, raw ambiguous links, per-system flags and conflict list.
    dump("private/catalog.json", dict(inputs=INPUTS, id_columns=header[4:11], records=coll))
    dump("private/differences.json", differences)
    dump("data/open-readings.json", public_info)
    # Exclude even per-character GHC availability or disagreements from the public projection.
    with (ROOT/"reports/catalog-review.tsv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["seq", "character_code", "reported_code", "reason"])
        w.writerows(row for row in differences if "gong_huangcheng" not in row[-1])
    report = dict(inputs=INPUTS, inventory=len(codes), entries=len(ds["rows"]),
                  rhyme_rows=sum(map(len, rhymes.values())), counts=counts, source_cell_states=statuses,
                  review=Counter(r[-1] for r in differences),
                  public_sha256=sha256((ROOT/"data/open-readings.json").read_bytes()).hexdigest())
    dump("reports/catalog.json", report, True)
    print(counts, report["review"])


if __name__ == "__main__":
    import argparse
    import urllib.request
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Download missing pinned inputs locally")
    if parser.parse_args().fetch:
        for name, (url, digest, _) in INPUTS.items():
            path = ROOT / name
            if path.exists():
                continue
            with urllib.request.urlopen(url, timeout=60) as response:
                data = response.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"Unexpected download for {name}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    build()
