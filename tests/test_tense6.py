"""Offline checks and optional remeasurement of the equal-duration controls."""
from hashlib import sha256
from importlib.util import find_spec
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/"reports"/(name+".json")).read_bytes())


class TenseWindows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = read("tense6")

    def test_frozen_controls(self):
        for path, digest in self.report["hashes"].items():
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        original = read("tense")["pairs"]
        windows = read("abx-windows")["groups"]["tense"]
        self.assertEqual(set(self.report["pairs"]), set("ku ka tu ta lu la".split()))
        for name, row in self.report["pairs"].items():
            for tag in "ABCD":
                x = original[name]["records"][tag]
                self.assertEqual(sha256((ROOT/x["file"]).read_bytes()).hexdigest(),
                                 row["original_sha256"][tag])
            for tag, x in zip("AD",windows[name]["items"]):
                self.assertEqual(x["source"],row["original_sha256"][tag])
                self.assertEqual(sha256((ROOT/x["file"]).read_bytes()).hexdigest(),
                                 row["published_sha256"][tag])
                self.assertEqual(row["starts"][tag],x["start"])
            self.assertLessEqual(row["last_exclusive_sample"],row["fade_begin"])
            self.assertFalse(row["aligned"])
            self.assertTrue(all(row["exact_samples"].values()))
            residual = row["rms_residual"]
            self.assertLessEqual(max(residual["copy"],residual["scaled"]),1e-9)
            self.assertLessEqual(residual["B_vs_published_D"],.001)
            self.assertGreater(residual["offset"],.01)

    def test_counterexamples(self):
        pairs = self.report["pairs"]
        self.assertEqual({n for n,r in pairs.items() if r["eligible"]},{"tu","lu","la"})
        self.assertEqual({n for n,r in pairs.items() if r["published_AD"]["state"]=="drop"},
                         {"tu","la"})
        self.assertEqual({n for n,r in pairs.items() if r["spectral"]["oldA"]["state"]!="null"},
                         {"lu"})
        self.assertEqual(len(set(map(tuple,self.report["cells_ms_ms_Hz"]))),27)
        for n, r in pairs.items():
            tests = r["spectral"]
            for cell in [r["published_AD"], *tests.values()]:
                x = cell["delta_dB"]
                self.assertEqual(len(x),27)
                self.assertEqual(cell["n_drop"],sum(d>=3 for d in x))
                self.assertEqual(cell["n_null"],sum(abs(d)<=1 for d in x))
                self.assertEqual(cell["state"]=="drop",min(x)>=3)
                self.assertEqual(cell["state"]=="null",max(map(abs,x))<=1)
            for label in ("AC","BD","Ascaled","AA"):
                self.assertEqual(tests[label]["state"],"null")
            for label in ("AB","CD","AD"):
                self.assertEqual(tests[label]["state"]=="drop",r["eligible"])
            self.assertEqual(tests["DA"]["delta_dB"],[-x for x in tests["AD"]["delta_dB"]])
            if not r["eligible"]:
                self.assertEqual(tests["AD"]["min_at"][0],50)

    @unittest.skipUnless(all(find_spec(m) for m in ("numpy","scipy","parselmouth","espeakng_loader")),
                         "Requires optional synthesis dependencies")
    def test_remeasure(self):
        from scripts.tense6 import review
        recalculated = json.loads(json.dumps(review(), allow_nan=False))
        for name, row in self.report["pairs"].items():
            check = recalculated["pairs"][name]
            self.assertEqual(row["eligible"],check["eligible"])
            self.assertEqual(row["published_AD"],check["published_AD"])
            self.assertEqual(row["spectral"],check["spectral"])
            for k,v in row["rms_residual"].items():
                self.assertAlmostEqual(v,check["rms_residual"][k],places=10)
