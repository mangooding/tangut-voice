from hashlib import sha256
import unittest

from scripts.fourth import ROOT, audit, load


class Fourth(unittest.TestCase):
    def test_rebuild(self):
        result, silent = audit()
        self.assertEqual(result, load("reports/fourth.json"))
        self.assertEqual((ROOT/"reports/silent-fourth.tsv").read_bytes(), silent.encode())
        self.assertEqual(result["new"], [])
        self.assertEqual(len(result["silent"]), 156)
        self.assertEqual(result["unknown_in_queue"], 65)
        self.assertEqual(len(result["context"]), 12)
        self.assertEqual(sum(bool(item["tracks"]) for item in result["context"].values()), 7)
        self.assertFalse(set(result["context"])-set(result["silent"]))

    def test_editions(self):
        probe = load("reports/edition-audio.json")
        self.assertEqual(list(probe["pairs"]), ["t","m","l","tsjw"])
        for p in probe["pairs"].values():
            for r in p["items"]:
                self.assertEqual(r["issues"], [])
                self.assertEqual(sha256((ROOT/r["file"]).read_bytes()).hexdigest(), r["sha256"])
                self.assertTrue(all(q["frames"]>=3 for q in r["F1"].values()))
            for tag,(i,j) in {"observed":(0,1),"swapped":(1,0),"copy_a":(0,0),"copy_schwa":(1,1)}.items():
                a,b=(p["items"][k]["F1"] for k in (i,j))
                diff=[a[k]["Hz"]-b[k]["Hz"] for k in ("4500","5000","5500")]
                self.assertEqual(p[tag]["delta_Hz"],diff)
                self.assertEqual(p[tag]["passed"],min(diff)>=80)
                self.assertEqual(p[tag]["passed"],tag=="observed")

    def test_position_withheld(self):
        fig = load("reports/rhyme70.json")
        for r in (fig["result"],fig["control"]):
            self.assertFalse(r["passed"])
            self.assertGreater(max(r["errors_px"]),6)
            self.assertFalse(all(r["outside"]))
        self.assertIn("U+18D16",load("reports/fourth.json")["silent"])

    def test_abx_cues(self):
        durations=load("reports/abx-duration.json")
        windows=load("reports/abx-windows.json")
        for d in (durations,windows):
            for k,h in d["hashes"].items():
                self.assertEqual(sha256((ROOT/k).read_bytes()).hexdigest(),h)
        for fam,count,stable in (("ng",16,13),("tense",6,6)):
            groups=durations["groups"][fam]
            self.assertEqual(len(groups),count)
            self.assertEqual(sum(g["active"]["stable"] for g in groups.values()),stable)
            for name,g in groups.items():
                self.assertTrue(g["distinct_duration"])
                w=windows["groups"][fam][name]
                self.assertTrue(w["test"]["eligible"])
                self.assertFalse(w["negative"]["eligible"])
                self.assertLessEqual(max(map(abs,w["test"]["delta_ms"])),10)
                for a,b in zip(g["items"],w["items"]):
                    self.assertFalse(any(c["stable"] for c in a["controls"].values()))
                    self.assertEqual(a["sha256"],b["source"])
                    self.assertEqual(sha256((ROOT/b["file"]).read_bytes()).hexdigest(),b["sha256"])
                    self.assertEqual(b["samples"],3528)
                    self.assertLessEqual(abs(b["error_dB"]),.05)
                    self.assertLessEqual(b["peak"],.92)
