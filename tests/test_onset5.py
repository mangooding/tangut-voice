"""The stored fifth-round report can be checked without the optional DSP stack."""
from collections import Counter
from hashlib import sha256
from importlib.util import find_spec
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT/"reports"/(name+".json")).read_bytes())


class OnsetSpectrum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = load("onset5")

    def test_holdout_and_hashes(self):
        r = self.report
        for path,h in r["hashes"].items():
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),h)
        controls = r["controls"]
        self.assertEqual(set(controls), {"m/b-je","n/d-je","legacy08"})
        for row in [*r["pairs"].values(),*controls.values()]:
            for source in row["items"]:
                self.assertEqual(sha256((ROOT/source["file"]).read_bytes()).hexdigest(),source["sha256"])
        windows = load("abx-windows")["groups"]["ng"]
        self.assertEqual(set(windows),set(r["pairs"]))
        for k,pair in windows.items():
            for actual,expected in zip(r["pairs"][k]["items"],pair["items"]):
                self.assertEqual(actual,{field:expected[field] for field in actual})
        voices = Counter(pair["voice"] for pair in r["pairs"].values())
        self.assertEqual(voices,{"en":2,"es":10,"pl":4})
        self.assertEqual(set(r["held_out"]),set(voices))
        for v,phases in r["held_out"].items():
            for phase in ("early","late"):
                self.assertEqual(phases[phase]["training"],{s:n for s,n in voices.items() if v!=s})
                self.assertAlmostEqual(sum(phases[phase]["axis_dB"]),0,places=6)

    def test_projection_and_controls(self):
        r = self.report
        self.assertEqual(r["criterion_dB"],3)
        for group in [*r["pairs"].values(),*r["controls"].values()]:
            for key in ("early","late"):
                if key not in group:
                    continue
                p = group[key]
                values = p["scores_dB"]
                self.assertEqual(len(values),3)
                self.assertEqual(p["state"],"forward" if min(values)>=3 else
                                 "reverse" if max(values)<=-3 else "mixed")
                self.assertEqual(p["copies"],[[0,0,0],[0,0,0]])
                self.assertEqual(p["swap"],[-v for v in values])
                for row in p["attenuation"]:
                    self.assertLess(max(abs(x-y) for x,y in zip(row,values)),.001)
        pairs = r["pairs"]
        self.assertEqual(sum(v["early"]["state"]=="forward" for v in pairs.values()),16)
        self.assertEqual({k for k,v in pairs.items() if v["late"]["state"]=="reverse"},
                         {"pl:Njw'y","es:Njw'o"})
        self.assertEqual({k for k,v in pairs.items() if v["late"]["state"]=="mixed"},
                         {"es:Nw'e","es:Nw'i","es:Nw'o"})
        self.assertEqual(r["no_stable_duration"],{"early":{"forward":3},"late":{"mixed":3}})
        for name in r["controls"]:
            self.assertEqual(r["controls"][name]["early"]["state"],"forward")

    @unittest.skipUnless(find_spec("numpy") and find_spec("parselmouth"),"optional acoustic libraries")
    def test_remeasure(self):
        from scripts.onset5 import run,state
        result = run()
        for group in ("pairs","controls"):
            for key,row in result[group].items():
                for phase in ("early","late"):
                    if phase in row:
                        stored = self.report[group][key][phase]
                        self.assertEqual(row[phase]["state"],stored["state"])
                        for a,b in zip(row[phase]["scores_dB"],stored["scores_dB"]):
                            self.assertAlmostEqual(a,b,places=5)
        self.assertEqual(state([3,None,3]),"abstain")
        self.assertEqual(state([3,3,3]),"forward")
        self.assertEqual(state([3,2.99,3]),"mixed")
        self.assertEqual(state([-3,-3,-3]),"reverse")
