from collections import Counter
from hashlib import sha256
from importlib.util import find_spec
import unittest

from scripts.fifth import ROOT, load, review, rows, READINGS


class Fifth(unittest.TestCase):
    def test_rebuild(self):
        data, text=review()
        self.assertEqual(data,load("reports/fifth.json"))
        self.assertEqual((ROOT/"reports/silent-fifth.tsv").read_bytes(),text.encode())
        self.assertEqual(set(data["new"]),set(READINGS))
        self.assertEqual(len(data["silent"]),154)
        self.assertEqual(data["playable"]+len(data["silent"]),6177)
        self.assertTrue(set(data["loci"])<=set(data["silent"]))
        self.assertEqual(data["context"].keys(),{"U+170D0"})
        self.assertEqual(len(rows("loci.tsv")),15)
        self.assertEqual(Counter(r["原分组"] for r in rows("silent-fifth.tsv")),
                         {"核其他体系转写":19,"寻找新来源":72,"校订残缺原栏":63})

    def test_tone(self):
        m={r["code"]:r for r in rows("miyake5.tsv")}
        self.assertEqual(len(m),184)
        self.assertEqual(m["U+17B70"]["status"],"id_conflict")
        self.assertEqual(m["U+171E5"]["tone"],"4")
        grades=rows("primary-followup.tsv")
        self.assertEqual(Counter(m[r["code"]]["tone"] for r in grades),
                         {"0":86,"1":2,"2":4,"4":1})
        for r in grades:
            self.assertEqual(m[r["code"]]["status"],"matched")
            self.assertFalse(m[r["code"]]["grade"])

    def test_calibration(self):
        data=load("reports/breathy.json")
        self.assertEqual(list(data["groups"]),list("mnl"))
        for group in data["groups"].values():
            for test in group["F1"].values():
                self.assertGreaterEqual(test["gap_Hz"],60)
                self.assertFalse(test["copy"] or test["reverse"])
            for case in group["items"].values():
                raw=[]
                for name in ("base","mixed","air"):
                    item=case["files"][name]
                    b=(ROOT/item["file"]).read_bytes()
                    self.assertEqual(sha256(b).hexdigest(),item["sha256"])
                    raw.append(b)
                self.assertEqual(len(set(raw)),3)
                self.assertEqual(len(set(map(len,raw))),1)
                self.assertEqual(len({r[:44+2*case["start"]] for r in raw}),1)
                self.assertFalse(case["files"]["mixed"]["issues"])
                self.assertGreaterEqual(case["tests"]["actual"]["drop"],.08)
                self.assertEqual([k for k,v in case["tests"].items() if v["passed"]],["actual"])
        c=data["context"]
        self.assertEqual(c["ipa"].replace("ˈ",""),"dʒɨw")
        self.assertEqual(sha256((ROOT/c["file"]).read_bytes()).hexdigest(),c["sha256"])

    @unittest.skipUnless(all(find_spec(k) for k in ("numpy","scipy","parselmouth","espeakng_loader")),
                          "requires synthesis dependencies")
    def test_resynthesis(self):
        from scripts.breathy import mix, check
        for group in load("reports/breathy.json")["groups"].values():
            for case in group["items"].values():
                original=(ROOT/case["files"]["base"]["file"]).read_bytes()
                start,end,mixed,air=mix(original)
                self.assertEqual([start,end],[case["start"],case["end"]])
                for name,raw in [("mixed",mixed),("air",air)]:
                    entry=case["files"][name]
                    self.assertEqual(sha256(raw).hexdigest(),entry["sha256"])
                    self.assertAlmostEqual(check(raw,end)["periodicity"],entry["tail"]["periodicity"],places=6)
