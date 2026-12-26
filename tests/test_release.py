from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from scripts.build import ROOT, render
from scripts.recitation import HASH, MP3, extract, review


class Release(unittest.TestCase):
    def test_media(self):
        with TemporaryDirectory() as folder:
            site = Path(folder)
            page = render(ROOT/'audio', site)
            self.assertNotIn("base64,", page)
            self.assertNotIn("@@", page)
            files = list((site/"media").iterdir())
            self.assertEqual(len(files), 104)
            self.assertEqual(len([f for f in files if f.suffix == ".wav"]), 102)
            for f in files:
                self.assertEqual(sha256(f.read_bytes()).hexdigest(), f.stem)
                self.assertIn("media/"+f.name, page)
        self.assertEqual(sha256((ROOT/MP3).read_bytes()).hexdigest(), HASH)

    def test_poem(self):
        expected = json.loads((ROOT/"data/recitation.json").read_bytes())
        self.assertEqual([len(l["tokens"]) for l in expected["lines"]], [10, 6, 11, 7])
        self.assertEqual(expected["review"]["mismatches"], [])
        self.assertEqual(expected["review"]["distinct"], 28)
        if shutil.which("ffprobe"):
            result = extract()
            if (ROOT/"synthesis/entries.json.gz").is_file():
                self.assertEqual(review(result), expected["review"])
            del expected["review"]
            self.assertEqual(result, expected)
