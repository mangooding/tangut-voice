"""No synthesis or network needed to verify onset evidence."""
from importlib.util import find_spec
import json
import unittest
from scripts.nasal import ROOT, VOICES, FLOORS, compare, digest, evaluate, matched, score
from scripts import nasal_timing


class OnsetChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads((ROOT/"reports/nasal.json").read_bytes())

    def pairs(self):
        yield self.d["legacy08"]
        yield self.d["null10"]
        for v in VOICES:
            for ending in "aiu":
                yield self.d["calibration"][v][ending]
        if self.d["target"]:
            yield self.d["target"]
        yield from self.d["library"]["pairs"].values()

    def test_matching(self):
        raw = (ROOT/"data/listening.json").read_bytes()
        lib = self.d["library"]
        self.assertEqual(digest(raw), lib["index_sha256"])
        matches = dict(matched(json.loads(raw)["clips"]))
        self.assertEqual(lib["n"], len(matches))
        self.assertEqual(matches, {k:t["items"][1]["control"] for k,t in lib["pairs"].items()})
        for key, counts in lib["counts"].items():
            for state in ("met", "below", "abstain"):
                observed = sum(t["contrast"][key]["state"] == state for t in lib["pairs"].values())
                self.assertEqual(counts.get(state, 0), observed)

    def test_provenance_and_controls(self):
        for path, sha in {**self.d["parameters"]["source_sha256"], **self.d["hashes"]}.items():
            self.assertEqual(digest((ROOT/path).read_bytes()), sha, path)
        for pair in self.pairs():
            self.assertEqual(pair["items"][0]["voice"], pair["items"][1]["voice"])
            for item in pair["items"]:
                if item.get("issues"):
                    self.assertTrue(pair["excluded"])
                    continue
                self.assertEqual(digest((ROOT/item["file"]).read_bytes()), item["sha256"])
            if pair.get("excluded"):
                continue
            self.assertEqual(pair["contrast"], compare(pair["features"]))
            self.assertEqual(pair["swap"], compare(pair["features"][::-1]))
            self.assertTrue(all(pair["checks"].values()))
            for v in pair["copy"].values():
                self.assertEqual(v["delta"], [0, 0, 0])
        for result in self.d["null10"]["contrast"].values():
            self.assertEqual(result["delta"], [0, 0, 0])

    def test_decision(self):
        scores = {v:score(self.d["calibration"][v].values()) for v in VOICES}
        self.assertEqual(self.d["scores"], scores)
        best = max((v for v in VOICES if scores[v] is not None), key=scores.get, default=None)
        self.assertEqual(best, self.d["selected"])
        target = self.d["target"]
        self.assertEqual(bool(best), bool(target))
        if best:
            self.assertEqual(target["items"][0]["voice"], best)
        value = score([target]) if best else None
        baseline = self.d["legacy08"]["contrast"]["rise_db"]["delta"]
        delta = round(value-min(baseline), 6) if value is not None and len(baseline)==3 else None
        self.assertEqual(delta, self.d["increase_db"])
        self.assertEqual(delta is not None and delta >= 3, self.d["enhanced"])

    def test_missing_and_inconsistent(self):
        record = {str(f):{"rise_db":0, "low_db":4} for f in FLOORS}
        other = {str(f):{"rise_db":6, "low_db":0} for f in FLOORS}
        self.assertEqual(compare([record, other])["rise_db"]["state"], "met")
        other[str(FLOORS[-1])]["rise_db"] = 5
        self.assertEqual(compare([record, other])["rise_db"]["state"], "abstain")
        other[str(FLOORS[0])] = None
        self.assertEqual(compare([record, other])["low_db"]["state"], "abstain")

    def test_timing(self):
        d = json.loads((ROOT/"reports/nasal-timing.json").read_bytes())
        for path, sha in d["hashes"].items():
            self.assertEqual(digest((ROOT/path).read_bytes()), sha, path)
        self.assertTrue(d["controls_ok"] and d["all_four_met"])
        self.assertEqual(len(d["pairs"]), 6)
        for trial in d["pairs"].values():
            raw = []
            for item in trial["items"]:
                self.assertFalse(item["issues"])
                raw.append((ROOT/item["file"]).read_bytes())
                self.assertEqual(digest(raw[-1]), item["sha256"])
            self.assertEqual(nasal_timing.timing(*trial["features"]), trial["result"])
            self.assertEqual(trial["result"]["status"], "met")
            if find_spec("numpy") and find_spec("parselmouth"):
                for k,v in nasal_timing.evaluate(raw).items():
                    self.assertEqual(trial[k], v)
        self.assertEqual(d["controls"]["delayed"]["delta_ms"], [0]*3)
        self.assertEqual(d["controls"]["identical"]["delta_ms"], [0]*3)

    @unittest.skipUnless(find_spec("numpy") and find_spec("parselmouth"), "optional acoustic libraries")
    def test_nonspeech_counterexample(self):
        # A spectral step alone can satisfy the statistic. It cannot identify a stop.
        import io
        import wave
        import numpy as np
        from scripts.nasal import SR, features
        t = np.arange(SR)/SR
        base = np.sin(t*135*2*np.pi)*.35
        result = []
        for signal in (base, base+np.sin(t*3000*2*np.pi)*.05*(t>.090)):
            f = io.BytesIO()
            with wave.open(f, "wb") as wav:
                wav.setparams((1, 2, SR, 0, "NONE", "not compressed"))
                wav.writeframes(np.rint(signal*32767).astype("<i2").tobytes())
            result.append(features(f.getvalue()))
        self.assertEqual(compare(result)["rise_db"]["state"], "met")
        self.assertEqual(compare(result)["low_db"]["state"], "below")

    @unittest.skipUnless(find_spec("numpy") and find_spec("parselmouth"), "optional acoustic libraries")
    def test_waveforms(self):
        for pair in self.pairs():
            if not pair.get("excluded"):
                for key, item in evaluate(pair["items"]).items():
                    self.assertEqual(item, pair[key], pair["items"][0]["file"])
