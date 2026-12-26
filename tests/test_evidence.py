import json
import unittest
from scripts.evidence import INPUTS, ROOT, audit, blind_gate, west_rows


class Evidence(unittest.TestCase):
    def test_seen_is_never_a_holdout(self):
        for group in ["1842", "3909", "3910", "3911", "3910+3911", "", "unverified"]:
            with self.subTest(group=group), self.assertRaises(ValueError):
                blind_gate([{"留出来源组": group}], {"1842", "3909", "3910+3911"})

    def test_transcription_change_rejected(self):
        source = {"code": "U+17449", "position": "3909·02:20", "West": "dmi",
                  "Tai": "d.mi", "Stein1928": "—"}
        row = ["02:20", "𗑉", "", "", "d.mi", "dmi", "", ""]
        table = {"3909": [row]}
        self.assertEqual(west_rows([source], table)[0]["status"], "不同写法，未决")
        row[4] = "dmi"
        with self.assertRaises(ValueError):
            west_rows([source], table)

    def test_snapshot(self):
        report = json.loads((ROOT/"reports/evidence.json").read_bytes())
        self.assertEqual(len(report["transcriptions"]), 8)
        self.assertEqual(report["palm"]["location_counts"],
                         {"正文夏词": 15, "正文左注": 7, "俄影夏词": 23, "俄影左注": 10})
        self.assertEqual(len(report["fanqie"]), 8)
        self.assertEqual([(r["code"], r["note"]) for r in report["fanqie"]
                          if not r["same_tone"]], [("U+186A2", "上")])
        self.assertEqual(report["blind"]["denominator"], 0)
        self.assertIsNone(report["blind"]["rate"])

    @unittest.skipUnless(all((ROOT / x[0]).exists() for x in INPUTS.values()),
                         "Run python scripts/evidence.py --fetch for source verification")
    def test_recompute(self):
        self.assertEqual(audit(), json.loads((ROOT/"reports/evidence.json").read_bytes()))
