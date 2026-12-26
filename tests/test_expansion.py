"""Check all released routes and the provenance chain without research dependencies."""
from hashlib import sha256
from importlib.util import find_spec
import json
import unittest
import wave

from scripts.build import ROOT, load
from scripts.gaps import queue
from scripts.phonemes import map_reading


def read(path):
    return json.loads((ROOT / path).read_bytes())


def fingerprint(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


class Expansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot = read("reports/segment-pilot.json")
        cls.first = read("reports/expansion.json")
        cls.recheck = read("reports/recheck.json")
        cls.bank = read("data/listening.json")

    def test_plan_and_batches(self):
        p, a, b = self.pilot, self.first, self.recheck
        self.assertTrue(p["passed"])
        for item in [a, b]:
            self.assertEqual(item["parameters"], p["parameters"])
        for path, digest in p["parameters"]["source_sha256"].items():
            self.assertEqual(fingerprint(path), digest, path)
        for path, digest in [
                ("reports/segment-pilot.json", a["pilot_sha256"]),
                ("reports/expansion.json", b["first_pass_sha256"]),
                ("scripts/expand.py", a["script_sha256"]),
                ("scripts/recheck.py", b["script_sha256"]),
                ("data/listening.json", b["index_sha256"])]:
            self.assertEqual(fingerprint(path), digest, path)
        self.assertEqual([(r["cutoff"], r["playable"]) for r in a["batches"]],
                         [(128, 125), (1024, 998), (6177, 6001)])
        self.assertEqual([r["passed"] for r in p["checks"]], [True]*15)
        self.assertEqual([r["passed"] for r in p["negatives"]], [False]*9)
        for r in p["checks"] + p["negatives"]:
            self.assertEqual(r["measured"] >= r["minimum"], r["passed"])
        for row in p["probes"].values():
            self.assertFalse(row["issues"])
            self.assertEqual(fingerprint("audio/probes/"+row["sha256"]+".wav"), row["sha256"])
        for row in p["collisions"]:
            for raw in row["inputs"]:
                self.assertEqual(map_reading(raw, row["system"]).key, row["key"])

    def test_all_routes(self):
        legacy = {item["code"] for item in load()[0]}
        pairs = read("data/open-readings.json")["records"]
        routes, other = self.bank["routes"], self.bank["other"]
        self.assertEqual(set(routes), set(pairs) - legacy)
        used, silent, counts = set(), [], [0, 0]
        for code, slots in routes.items():
            self.assertEqual(len(slots), 2)
            for i, scheme in enumerate(("li", "miyake")):
                plan = map_reading(pairs[code][i], scheme)
                reason = self.first["withheld"].get(code, {}).get(str(i))
                if isinstance(plan, str):
                    self.assertEqual(reason, plan)
                    self.assertIsNone(slots[i])
                    continue
                key = plan.key
                if reason:
                    self.assertEqual(reason, "engine_ipa")
                    self.assertTrue(self.first["controls"][key]["issues"])
                    edit = self.recheck["reruns"].get(key)
                    if not edit:
                        self.assertIsNone(slots[i])
                        continue
                    self.assertIn(code, edit["recovered"])
                    key = edit["voice"] + ":" + edit["ph"]
                self.assertEqual(slots[i], [key, list(plan.losses)], code)
                self.assertEqual(self.bank["clips"][key][1].replace("ˈ", ""), plan.target)
                used.add(key)
                counts[i] += 1
            if code in other:
                self.assertFalse(any(slots))
                scheme, text, key, rev = other[code]
                self.assertEqual(self.recheck["supplementary_review"][code]["forms"][scheme], text)
                self.assertEqual(self.recheck["revisions"][scheme], rev)
                self.assertEqual(self.bank["clips"][key][1].replace("ˈ", ""), text)
                self.assertFalse(self.first["controls"][key]["issues"])
            elif not any(slots):
                silent.append(code)
        self.assertEqual(silent, self.recheck["silent"])
        self.assertEqual(queue().encode(), (ROOT/"reports/silent.tsv").read_bytes())
        self.assertEqual((counts, len(silent), len(other)), ([5938, 5944], 171, 5))
        self.assertEqual(used, set(self.bank["clips"]))
        shared = sum(bool(x and y and x[0] == y[0]) for x, y in routes.values())
        both = sum(all(pair) for pair in routes.values())
        self.assertEqual(self.recheck["totals"], dict(legacy=len(legacy), li=counts[0], miyake=counts[1],
                         both=both, shared=shared, supplemental=len(other), waves=len(used),
                         playable=len(pairs)-len(silent)))

    def test_every_wave(self):
        rows = [r for r in self.first["controls"].values() if not r["issues"]]
        rows.extend(self.recheck["reruns"].values())
        self.assertEqual(len(rows), 1440)
        self.assertEqual({p.stem for p in (ROOT/"audio/library").glob("*.wav")}, {r["sha256"] for r in rows})
        for r in rows:
            self.assertFalse(r["issues"])
            key = r["voice"] + ":" + r["ph"]
            m = r["metrics"]
            self.assertEqual(self.bank["clips"][key],
                             [r["sha256"], r["ipa"], m["ms"], m["start_hz"], m["end_hz"]])
            self.assertTrue(0.10 <= m["peak"] <= 0.95 and m["mid_pairs"] >= 3 and m["voiced"] >= 20)
            self.assertTrue(all(abs(m[k]-135) <= 8 for k in ("start_hz", "end_hz")))
            path = ROOT/"audio/library"/(r["sha256"]+".wav")
            self.assertEqual(fingerprint(path), r["sha256"])
            with wave.open(str(path)) as wav:
                self.assertEqual(wav.getparams()[:4], (1, 2, 22050, m["samples"]))
                self.assertTrue(.28 <= wav.getnframes()/22050 <= 1.15)
                self.assertEqual(len(wav.readframes(wav.getnframes())), 2*m["samples"])

    @unittest.skipUnless(all(find_spec(x) for x in ("espeakng_loader","parselmouth","scipy")),
                         "optional acoustic analysis dependencies")
    def test_remeasure_pilot(self):
        from scripts.segments import features, measure, contrasts
        measured = {}
        for key, row in self.pilot["probes"].items():
            raw = (ROOT/"audio/probes"/(row["sha256"]+".wav")).read_bytes()
            measured[key] = dict(metrics=measure(raw), **features(raw))
        self.assertEqual(contrasts(measured), self.pilot["checks"])
        self.assertEqual([r for r in contrasts(measured, True) if " F1 " not in r["test"]],
                         self.pilot["negatives"])
