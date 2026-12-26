from hashlib import sha256
from importlib.util import find_spec
import json
import unittest

from scripts.review_queue import ROOT, tables


def read(name):
    return json.loads((ROOT/"reports"/(name+".json")).read_bytes())


class Recovery(unittest.TestCase):
    def test_review(self):
        d = read("recovery")
        self.assertEqual(list(d["records"]),read("recheck")["silent"])
        for code, record in d["records"].items():
            self.assertTrue(record["ref"] and record["reason"])
            self.assertEqual("reading" in record,code in d["new"])
            self.assertEqual("reading" not in record,code in d["silent"])
            if "reading" in record:
                self.assertTrue(record["source"].startswith("https://"))
                name, form, key, rev = record["reading"]
                self.assertNotIn("?",form)
                self.assertIn(key,d["releases"])
                if rev:
                    self.assertEqual(read("recheck")["supplementary_review"][code]["forms"][name],form)
        self.assertEqual([len(d[k]) for k in ("new","silent")],[15,156])
        self.assertEqual(d["playable"],6021)
        self.assertTrue(d["records"]["U+187F0"]["source"].endswith("tn42-2.pdf#page=17"))
        for key in ["U+18D20","U+187FA","U+187ED","U+187EE","U+187EF","U+18403"]:
            self.assertIn(key,d["silent"])
        for name,expected in tables().items():
            self.assertEqual((ROOT/"reports"/name).read_bytes(),expected)
        for name,digest in d["hashes"].items():
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),digest)
        for row in d["releases"].values():
            self.assertEqual(row["ipa"].replace("ˈ",""),row["target"])
            self.assertEqual(sha256((ROOT/row["file"]).read_bytes()).hexdigest(),row["sha256"])

    def test_contrasts(self):
        d = read("recovery-probes")
        self.assertFalse(d["results"]["ld"]["eligible"])
        self.assertTrue(d["results"]["k"]["eligible"])
        self.assertEqual(sha256((ROOT/"docs/recovery-plan.md").read_bytes()).hexdigest(),d["plan_sha256"])
        self.assertEqual(sha256((ROOT/"scripts/recovery_probes.py").read_bytes()).hexdigest(),d["script_sha256"])
        for voice in ("es","en","de"):
            self.assertIn("engine_ipa",d["probes"][voice+"-lɑɦ"]["issues"])
        retest = read("ld-retest")
        for path,digest in retest["hashes"].items():
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),digest)
        self.assertEqual(retest["selected"],"en")
        for result in retest["voices"].values():
            for trial in result["cases"].values():
                self.assertGreaterEqual(trial["delta"],6)
                self.assertFalse(trial["copy_passed"] or trial["reverse_passed"])
        rows = list(d["probes"].values()) + [row for v in retest["voices"].values()
            for sample in v["cases"].values() for row in sample["pair"].values()]
        for r in rows:
            if r.get("sha256"):
                raw = (ROOT/"audio/recovery"/(r["sha256"]+".wav")).read_bytes()
                self.assertEqual(sha256(raw).hexdigest(),r["sha256"])
                if all(find_spec(x) for x in ("parselmouth","numpy","scipy","espeakng_loader")):
                    from scripts.recovery_probes import score
                    self.assertEqual(score(raw, "ld" if r["target"].startswith("l") else "k"),
                                     (r["score"],r["location_ms"]))
