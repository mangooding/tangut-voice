from hashlib import sha256
import json
import unittest
from scripts.catalog import OPEN, classify, collect_rhymes
from scripts.inventory import ROOT, LIST


class Catalog(unittest.TestCase):
    def test_public_projection(self):
        raw = (ROOT / "data/open-readings.json").read_bytes()
        data = json.loads(raw)
        report = json.loads((ROOT / "reports/catalog.json").read_bytes())
        self.assertEqual(sha256(raw).hexdigest(), report["public_sha256"])
        codes = LIST.read_text().splitlines()
        self.assertEqual(list(data["records"]), codes)
        self.assertEqual(len(set(codes)), 6177)
        self.assertEqual(data["order"], list(OPEN))
        self.assertTrue(all(len(v) == 2 for v in data["records"].values()))
        for i, key in enumerate(OPEN):
            self.assertEqual(sum(bool(p[i]) for p in data["records"].values()), report["counts"]["public_"+key])
        self.assertEqual(data["records"]["U+18D20"], [None, None])

    def test_missing_and_uncertain(self):
        self.assertIsNone(classify("mi4", "miyake")["tone_class"])
        self.assertEqual(classify("mi4", "miyake")["grade"], 4)
        self.assertIsNone(classify("??<sub>?</sub>0", "miyake")["grade"])
        self.assertIsNone(classify("sa", "li_fanwen")["tone_class"])
        self.assertNotEqual(classify(None, OPEN[0])["state"], classify("", OPEN[0])["state"])

    def test_quarantine_and_duplicates(self):
        rows = [[str(i), "𗀀", code, ""]+[""]*36 for i, code in enumerate(
            ["U+17000", "U+17000", "U+17001", ""])]
        refs, errors = collect_rhymes(rows, {"U+17000"})
        self.assertEqual(len(refs["U+17000"]), 4)
        self.assertEqual([r[-1] for r in errors], ["code_mismatch", "code_empty"])
        self.assertFalse(any(r["tone_class"] for r in refs["U+17000"]))

    def test_private_when_rebuilt(self):
        path = ROOT / "private/catalog.json"
        if not path.exists():
            self.skipTest("Private research inputs not installed")
        records = json.loads(path.read_bytes())["records"]
        self.assertEqual(len(records), 6177)
        self.assertEqual(sum(len(r["rhyme_candidates"]) for r in records), 6112)
        self.assertEqual(sum(len(r["entries"]) for r in records), 6144)
        self.assertEqual(sum(sum(c["status"] == "exact" for c in r["rhyme_candidates"]) > 1
                             for r in records), 8)
