import unittest
from scripts.build import ROOT, load, render, validate


class Snapshot(unittest.TestCase):
    def test_coverage(self):
        rows, sources = load()
        self.assertEqual(len(sources), 8)
        self.assertEqual(sum(bool(x['ms']) for x in rows), 3)
        self.assertEqual(sum(bool(x['palm']) for x in rows), 11)
        self.assertEqual(sum(bool(x['fan']) for x in rows), 8)
        self.assertEqual([x['n'] for x in rows if x['cols'][0] != x['cols'][1]], [8, 17])
        self.assertEqual(rows[0]['fan'], rows[1]['x']+rows[2]['x'])

    def test_wrong_source(self):
        rows, sources = load()
        sources[0]['code'] = 'U+00000'
        with self.assertRaises(ValueError):
            validate(rows, sources)

    def test_wrong_tone(self):
        rows, sources = load()
        rows[0]['tone'] = 2
        with self.assertRaises(ValueError):
            validate(rows, sources)

    def test_rebuild(self):
        from filecmp import cmp
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as folder:
            output = Path(folder)/'rebuilt.html'
            render(ROOT/'audio', destination=output)
            self.assertTrue(cmp(output, ROOT/'index.html', shallow=False))
            render(None, destination=output)
            self.assertEqual(output.read_bytes(),render(None).encode())
        self.assertEqual(len(set(f.read_bytes() for f in (ROOT/'audio').glob('*.wav'))), 82)


if __name__ == '__main__':
    unittest.main()
