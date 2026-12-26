"""PCM routing and engineering checks, independent of the offline reader."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]


class AcousticChecks(unittest.TestCase):
    def test_routing_and_hashes(self):
        catalog = json.loads((ROOT/"data/candidate.json").read_text("utf8"))
        info = json.loads((ROOT/"reports/acoustics.json").read_text("utf8"))
        self.assertEqual(info["failures"], [])
        self.assertEqual(info["readings_sha256"], hashlib.sha256((ROOT/"data/readings.json").read_bytes()).hexdigest())
        self.assertEqual(len(catalog), 60)
        with (ROOT/"reports/acoustics.tsv").open(encoding="utf8", newline="") as f:
            records = list(csv.DictReader(f, delimiter="\t"))
        self.assertEqual(len(records), 180)
        self.assertEqual({(r["key"], r["mode"]) for r in records},
                         {(k, mode) for k in catalog for mode in ("demo", "flat", "candidate")})
        for r in records:
            key = r["key"]
            audio = ROOT/r["file"]
            self.assertEqual(hashlib.sha256(audio.read_bytes()).hexdigest(), r["sha256"])
            self.assertEqual(hashlib.sha256((ROOT/f"audio/{key}_flat.wav").read_bytes()).hexdigest(),
                             r["flat_sha256"])
            self.assertEqual(r["check"], "ok")
            self.assertEqual(r["VOT_ms"], "")
            with wave.open(str(audio)) as wav:
                self.assertEqual(wav.getparams()[:4], (1, 2, 22050, int(r["samples"])))
            if r["mode"] != "candidate":
                continue
            self.assertEqual(catalog[key]["file"], r["file"])
            self.assertEqual(catalog[key]["sha256"], r["sha256"])
            self.assertEqual(catalog[key]["ms"], int(r["ms"]))
            a, b = float(r["start_hz"]), float(r["end_hz"])
            self.assertEqual(catalog[key]["f"], [round(a), round(b)])
            if r["tone"] == "1":
                self.assertTrue(a > 145 and b < 125 and a-b >= 25)
            else:
                self.assertEqual(r["sha256"], r["flat_sha256"])
                self.assertTrue(max(abs(a-135), abs(b-135)) <= 8)
        self.assertEqual({p.name for p in (ROOT/"audio/candidate").glob("*.wav")},
                         {Path(r["file"]).name for r in records if r["mode"] == "candidate" and r["tone"] == "1"})

    @unittest.skipUnless(importlib.util.find_spec("parselmouth"), "needs synthesis/requirements.txt")
    def test_repeat_hl_and_reject_flat(self):
        from scripts.acoustics import falling, measure, verdict
        key = "01_U+17FC9_Li"
        flat = (ROOT/f"audio/{key}_flat.wav").read_bytes()
        m = measure(flat)
        self.assertEqual(verdict(m, "candidate", 1, m["samples"]), "pitch")
        catalog = json.loads((ROOT/"data/candidate.json").read_text("utf8"))
        self.assertEqual(falling(flat), (ROOT/catalog[key]["file"]).read_bytes())
