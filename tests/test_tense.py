"""Snapshot checks need only Python. Full remeasurement uses the research environment."""
from hashlib import sha256
from importlib.util import find_spec
import json
from pathlib import Path
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]


class Tense(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT/"reports/tense.json").read_bytes())
        cls.pairs = cls.report["pairs"]

    def test_controls_and_files(self):
        for path, digest in self.report["inputs"].items():
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest, path)
        self.assertEqual(set(self.pairs), {"ku", "ka", "tu", "ta", "lu", "la"})
        bank = json.loads((ROOT/"data/listening.json").read_bytes())
        source = json.loads((ROOT/"data/open-readings.json").read_bytes())["records"]
        for key, row in self.pairs.items():
            self.assertEqual([source[c] for c in row["codes"]], row["readings"])
            self.assertEqual({x[0] for c in row["codes"] for x in bank["routes"][c]}, {row["control"]})
            self.assertEqual(bank["clips"][row["control"]][0], row["records"]["A"]["sha256"])
            for tag in "ABCD":
                item = row["records"][tag]
                path = ROOT/item["file"]
                self.assertEqual(sha256(path.read_bytes()).hexdigest(), item["sha256"])
                with wave.open(str(path)) as f:
                    self.assertEqual(f.getparams()[:4], (1, 2, 22050, item["metrics"]["samples"]))
            self.assertEqual(len({row["records"][t]["sha256"] for t in "ABCD"}), 4, key)

    def test_selectivity_and_negatives(self):
        for key, row in self.pairs.items():
            self.assertTrue(all(row["checks"].values()) and row["eligible"], key)
            c = row["comparisons"]
            for tag in ("A", "B", "C", "reverse", "gain_only"):
                self.assertFalse(c[tag]["joint"], (key, tag))
            self.assertTrue(c["D"]["joint"])
            self.assertTrue(c["C"]["duration"])
            self.assertTrue(c["B"]["duration_unchanged"])
            self.assertTrue(c["gain_only"]["spectrum_unchanged"])
            for tag in "BCD":
                item = c[tag]
                self.assertFalse(row["records"][tag]["gate"])
                self.assertLessEqual(abs(item["delta_rms_dB"]), 3)
                self.assertLessEqual(abs(item["delta_F0_hz"]), 3)
                drops = item["drop_dB"]
                self.assertEqual(set(drops), {"40", "50", "60"})
                if tag in "BD":
                    self.assertGreaterEqual(min(drops.values()), 3)
                else:
                    self.assertLessEqual(max(map(abs, drops.values())), 1)
                if tag in "CD":
                    self.assertTrue(10 <= item["shortening_pct"] <= 28)

    def test_cross_syllable_counterexamples(self):
        # Post hoc. A single threshold with "lower = D" cannot classify these.
        records = [r["records"] for r in self.pairs.values()]
        for window in ("40", "50", "60"):
            self.assertGreater(max(r["D"]["median_dB"][window] for r in records),
                               min(r["A"]["median_dB"][window] for r in records))
        self.assertGreater(max(r["D"]["span_ms"] for r in records),
                           min(r["A"]["span_ms"] for r in records))

    @unittest.skipUnless(all(find_spec(k) for k in ("numpy", "parselmouth", "scipy", "espeakng_loader")),
                         "optional speech research tools")
    def test_recreate(self):
        from scripts.tense import analyze
        self.assertEqual(analyze(write=False)["pairs"], self.pairs)
