"""Check actual codepoints; optional full inventory text with one U+XXXXX per line."""
import argparse,json
from pathlib import Path
from fontTools.ttLib import TTFont
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(); p.add_argument('--inventory',type=Path); a=p.parse_args()
cmap=TTFont(root/'assets/Tangut.woff2').getBestCmap()
rows=json.loads((root/'data/readings.json').read_text(encoding='utf-8'))
expected={ord(r['x']) for r in rows} if not a.inventory else {int(x.strip().removeprefix('U+'),16) for x in a.inventory.read_text(encoding='utf-8-sig').splitlines() if x.strip()}
missing=sorted(expected-set(cmap)); print(json.dumps({'scope':'inventory' if a.inventory else '20 samples','cmap':len(cmap),'expected':len(expected),'missing':[f'U+{x:05X}' for x in missing]},ensure_ascii=False)); raise SystemExit(bool(missing))
