"""Recheck the immutable sixth-round release with no downloads or private data."""
from collections import Counter
import importlib.util
import unittest
import wave

from scripts.six import ROOT, REPORT, fingerprint, load, review, rows


class Sixth(unittest.TestCase):
    def test_release(self):
        record,outputs = review()
        self.assertEqual(record,load("six"))
        for name,raw in outputs.items():
            self.assertEqual(raw,(REPORT/name).read_bytes())
        self.assertEqual(set(record["new"]),{"U+173CD","U+17B3D","U+18166"})
        self.assertEqual(set(load("fifth")["silent"])-set(record["new"]),set(record["silent"]))
        self.assertEqual(record["playable"]+len(record["silent"]),6177)
        self.assertEqual(Counter(x["原分组"] for x in rows("silent-six")),
                         {"核其他体系转写":16,"校订残缺原栏":63,"寻找新来源":72})
        forms = rows("secondary-six")
        self.assertEqual(len(forms),22)
        self.assertEqual(sum(x["疑标"]=="1" for x in forms),5)
        for row in forms:
            if row["单字试读"]=="采用":
                self.assertNotIn("?",row["原录"])
                record_row = record["new"][row["code"]]["reading"]
                self.assertEqual([row["体系"],row["原录"],int(row["oldid"])],record_row[:2]+record_row[3:])
        self.assertEqual(record["new"]["U+17B3D"]["reading"][0],"nishida")

    def test_sources(self):
        heads = load("audit6")["heads"]
        self.assertEqual(len(heads),154)
        self.assertEqual(sum(bool(v["rhyme_matches"]) for v in heads.values()),71)
        self.assertEqual({k for k,v in heads.items() if v["code_conflicts"]},{"U+187EE","U+187EF"})
        self.assertFalse(any(v["manuscript"] or v["palm"] or v["complete_fan"] for v in heads.values()))
        self.assertEqual(heads["U+17316"]["lookup"],[])
        self.assertEqual(heads["U+17315"]["lookup"][0][0],3007)
        self.assertEqual(sum(any(any(t[1:]) for t in v["lookup"]) for v in heads.values()),42)
        self.assertEqual(len(rows("nishida6")),8)
        self.assertEqual(len(rows("sofronov6")),9)
        c = load("six")["clauson"]
        self.assertEqual(len(c),54)
        self.assertEqual(sum(v.count("#") for v in c.values()),57)
        self.assertIn("#5276",c["U+17252"])

    def test_qa_ablation_and_counterexamples(self):
        audio,m,r = load("six-audio"),load("medial6"),load("r6")
        t = audio["tense"]
        for stem in ("thi","tsi","tshi"):
            self.assertTrue(all(t["cases"][stem]["test"]["checks"].values()))
        self.assertTrue(all(v["actual"]["diff_ms"]>=15 for v in t["aspiration"].values()))
        for key in ("rw","ndZw"):
            self.assertTrue(audio["final"]["cases"][key]["tail"]["passed"])
            self.assertFalse(audio["final"]["glides"][key]["passed"])
            self.assertFalse(audio["final"]["passed"][key])
        self.assertEqual(m["passed"],{"e":True,"ə":False,"we":True,"nose":False,"juo":False})
        self.assertEqual(m["rows"]["pt:re"]["issues"],["engine_ipa"])
        self.assertTrue(r["passed"])
        self.assertEqual(len(r["tests"]),12)
        for trial in r["tests"]+m["tests"]["e"]:
            self.assertTrue(trial["actual"]["passed"])
            self.assertTrue(trial["passed"])
            self.assertFalse(any(trial[x]["passed"] for x in ("reverse","copy_a","copy_b")))


    def test_unseen_settings(self):
        tr = load("transfer6")
        self.assertEqual(len(tr["sets"]),9)
        self.assertFalse(tr["matched"])
        self.assertFalse(tr["exclusive"])
        self.assertEqual((tr["cross_forward"],tr["cross_missing"]),(16,4))
        for k,row in tr["sets"].items():
            result = row["tests"]["residual"]
            if k=="da:ə":
                self.assertTrue(all(t["state"]=="abstain" for t in result.values()))
                self.assertTrue(all("duration" in row["items"][s]["issues"] for s in "gdb"))
            else:
                self.assertEqual({p for p,v in result.items() if v["state"]=="forward"},{"Ng","Nd","Nb"})

    def test_file_integrity(self):
        seen = set()
        def visit(x):
            if isinstance(x,dict):
                if "file" in x:
                    self.assertEqual(fingerprint(x["file"]),x["sha256"])
                    seen.add(x["file"])
                for child in x.values():
                    visit(child)
            elif isinstance(x,list):
                for child in x:
                    visit(child)
        for name in ("six-audio","medial6","r6","windows6","transfer6"):
            visit(load(name))
        self.assertEqual(seen,{p.relative_to(ROOT).as_posix() for p in (ROOT/"audio/six").glob("*.wav")})

    def test_held_out_pairs(self):
        a,w = load("six-audio")["onsets"],load("windows6")
        self.assertEqual(len(a["folds"]),9)
        self.assertEqual(len(w["rows"]),54)
        for key,fold in a["folds"].items():
            train = [k for k in a["samples"] if all(x!=y for x,y in zip(k.split(":"),key.split(":")))]
            self.assertEqual(train,fold["training"])
            self.assertEqual(len(train),4)
            for pair,item in fold["residual"]["tests"].items():
                self.assertEqual(item["state"]=="forward",pair=="ng")
                self.assertNotEqual(item["state"],"abstain")
                self.assertTrue(all(v==0 for values in item["copies"] for v in values))
                self.assertEqual([-v for v in item["scores_dB"]],item["swap"])
                for i,s in enumerate(a["samples"][key][pair]):
                    row = w["rows"][f"{key}:{pair}:{i}"]
                    self.assertEqual(row["source"],s["sha256"])
                    with wave.open(str(ROOT/row["file"]),"rb") as f:
                        self.assertEqual((f.getframerate(),f.getnframes()),(22050,3528))

    @unittest.skipUnless(all(importlib.util.find_spec(k) for k in ("numpy","parselmouth","scipy","espeakng_loader")),
                         "optional synthesis tools")
    def test_recompute_axes_and_windows(self):
        import numpy as np
        from scripts import onset5 as o
        a,w = load("six-audio")["onsets"],load("windows6")
        pairs = {}
        for key,groups in a["samples"].items():
            pairs[key] = {}
            for name,items in groups.items():
                data = [o.read_sample(x,True) for x in items]
                for i,y in enumerate(data):
                    clip = w["rows"][f"{key}:{name}:{i}"]
                    np.testing.assert_array_equal(y,o.read_sample(clip,False))
                pairs[key][name] = data
        for key,fold in a["folds"].items():
            vectors = []
            for k in fold["training"]:
                ng,nd,mb = (o.difference(pairs[k][p],10) for p in ("ng","nd","mb"))
                vectors.append(ng-(nd+mb)/2)
            axis = np.mean(vectors,axis=0)
            np.testing.assert_allclose(axis,fold["residual"]["axis"])
            for name,pair in pairs[key].items():
                self.assertEqual(o.evaluate(pair,"early",axis),fold["residual"]["tests"][name])
