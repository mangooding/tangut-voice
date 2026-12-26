"""Verify the fixed review independently of any new synthesis."""
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

from scripts import legacy_segments as review


class LegacySegments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((review.ROOT/"reports/legacy-segments.json").read_bytes())
        cls.pairs = cls.report["pairs"]

    def test_recorded_inputs(self):
        for key, path in (("script_sha256", Path(review.__file__)),
                          ("input_sha256", review.ROOT/"data/readings.json"),
                          ("plan_sha256", review.ROOT/"docs/legacy-segments.md")):
            self.assertEqual(self.report[key], hashlib.sha256(path.read_bytes()).hexdigest())
        for pair in self.pairs.values():
            self.assertEqual(len(pair["items"]), 2)
            for item in pair["items"]:
                self.assertTrue(item["file"].endswith("_flat.wav"))
                self.assertEqual(item["sha256"], hashlib.sha256((review.ROOT/item["file"]).read_bytes()).hexdigest())

    def test_contrasts_negative_and_rejection(self):
        for num, (_, metric, cutoff) in review.DESIGN.items():
            pair = self.pairs[num]
            if num == "10":
                self.assertEqual(pair["verdict"], "null_ok")
                for name, delta in pair["delta"].items():
                    self.assertEqual(review.judge(pair["items"], name, 0)[1], delta)
                    self.assertTrue(delta and not any(delta))
                continue
            decision, delta = review.judge(pair["items"], metric, cutoff)
            self.assertEqual((decision, delta), (pair["verdict"], pair["delta"]))
            self.assertEqual(decision, "below" if num == "08" else "met")
        identical = [self.pairs["04"]["items"][0]] * 2
        self.assertEqual(review.judge(identical, "f2_drop_hz", 150)[0], "below")

    def test_instability_or_missing_frame_abstains(self):
        pair = json.loads(json.dumps(self.pairs["17"]["items"]))
        pair[0]["metrics"]["-28"]["high_friction_ms"] = 0
        self.assertEqual(review.judge(pair, "high_friction_ms", 20)[0], "abstain")
        pair[0]["metrics"]["-36"]["f2_windows"]["5000"][0]["hz"] = None
        self.assertEqual(review.judge(pair, "f2_drop_hz", 150)[0], "abstain")

    @unittest.skipUnless(importlib.util.find_spec("parselmouth"), "Praat dependency required")
    def test_remeasure(self):
        self.assertEqual(self.pairs, review.audit()["pairs"])
