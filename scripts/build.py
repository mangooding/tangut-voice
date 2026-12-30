"""Build a portable reader from the local snapshot, without any network calls."""
import argparse
import base64
import csv
from hashlib import sha256
import json
from pathlib import Path
import wave
if __package__:
    from .fourth import attach, ungraded
    from .fifth import apply as apply_fifth
    from .six import apply as apply_six
else:
    from fourth import attach, ungraded
    from fifth import apply as apply_fifth
    from six import apply as apply_six

ROOT = Path(__file__).resolve().parents[1]
SYSTEMS = ['Li', 'Gong', 'Miyake']


def validate(items, glosses):
    if len(items) != 20 or len({r['code'] for r in items}) != 20:
        raise ValueError('20 distinct code points required')
    expected = set()
    for n, r in enumerate(items, 1):
        if r['n'] != n or r['code'] != f"U+{ord(r['x']):05X}":
            raise ValueError(f"Unexpected character or sequence at {n}")
        if (len(r['cols']) != 3 or len(r['clips']) != 3 or r['tone'] not in (1, 2)
                or any(not s.endswith(str(r['tone'])) for s in r['cols'][:2])):
            raise ValueError(f"Readings or tone at {n}")
        if bool(r['wen']) != bool(r['fan']) or len(r['fan']) not in (0, 2):
            raise ValueError(f"Fanqie at {n}")
        expected.update((r['code'], p) for p in r['ms'])
    if len(glosses) != len(expected) or {(g['code'], g['position']) for g in glosses} != expected:
        raise ValueError('Manuscript locations mismatch')


def load():
    rows = json.loads((ROOT/'data/readings.json').read_text('utf-8'))
    with (ROOT/'data/glosses.tsv').open(encoding='utf-8', newline='') as f:
        glosses = list(csv.DictReader(f, delimiter='\t'))
    validate(rows, glosses)
    return rows, glosses


def encode(raw):
    return base64.b64encode(raw).decode('ascii')


def add_experiments(audio, listening, sounds):
    def verified(row):
        path = Path(row['file']).relative_to('audio')
        raw = (audio/path).read_bytes()
        if sha256(raw).hexdigest() != row['sha256']:
            raise ValueError(path)
        return sounds.setdefault(raw, len(sounds))

    change = json.loads((ROOT/'reports/recovery.json').read_bytes())
    for path, fingerprint in change['hashes'].items():
        if sha256((ROOT/path).read_bytes()).hexdigest() != fingerprint:
            raise ValueError('Outdated recovery: '+path)
    listening['trail'] = change['records']
    for code in change['new']:
        if any(listening['routes'][code]) or code in listening['other']:
            raise ValueError('Attempt to overwrite a reading: '+code)
        row = change['records'][code]
        listening['other'][code] = row['reading']
        listening['pending'].pop(code, None)
        key = row['reading'][2]
        result = change['releases'][key]
        m = result['metrics']
        clip = [verified(result), result['ipa'], m['ms'], m['start_hz'], m['end_hz']]
        if listening['clips'].setdefault(key, clip) != clip:
            raise ValueError('Unexpected source waveform: '+key)
    tense = json.loads((ROOT/'reports/tense.json').read_bytes())
    lab = listening['lab'] = {}
    for name, pair in tense['pairs'].items():
        if pair['eligible']:
            lab[name] = dict(codes=pair['codes'], forms=pair['readings'],
                sounds=[verified(pair['records'][key]) for key in 'ABCD'],
                db=round(pair['comparisons']['D']['drop_dB']['50'],2),
                shorter=round(pair['comparisons']['D']['shortening_pct'],2))
    nasal = json.loads((ROOT/'reports/nasal.json').read_bytes())
    lab['ng'] = dict(codes=['U+175DA'],sounds=[verified(r) for group in
        (nasal['calibration']['es']['a'], nasal['target']) for r in group['items']])
    previous = attach(listening, verified, nasal, tense)
    return apply_six(listening, verified, apply_fifth(listening, verified, previous))


def render(audio, site=None, destination=None):
    def asset(raw, mime, ext):
        if site is None:
            return 'data:' + mime + ';base64,' + encode(raw)
        cache = site/'media'
        cache.mkdir(parents=True, exist_ok=True)
        name = sha256(raw).hexdigest()+'.'+ext
        (cache/name).write_bytes(raw)
        return 'media/'+name

    rows, glosses = load()
    poem = json.loads((ROOT/'data/recitation.json').read_bytes())
    if audio:
        mp3 = (ROOT/poem['file']).read_bytes()
        if sha256(mp3).hexdigest() != poem['sha256']:
            raise ValueError('Unexpected recitation')
        poem['url'] = asset(mp3, 'audio/mpeg', 'mp3')
    inventory = (ROOT/'data/inventory.txt').read_text('ascii').splitlines()
    if len(set(inventory)) != 6177 or len(inventory) != 6177 or not {r['code'] for r in rows} <= set(inventory):
        raise ValueError('Inventory does not match sample')
    with (ROOT/'data/composition.tsv').open(encoding='utf-8') as f:
        composed = {r[0]:r[1] for r in list(csv.reader(f, delimiter='\t'))[1:]}
    source = json.loads((ROOT/'data/open-readings.json').read_text('utf-8'))
    review = {}
    with (ROOT/'reports/catalog-review.tsv').open(encoding='utf-8') as f:
        for item in csv.DictReader(f, delimiter='\t'):
            review.setdefault(item['character_code'], []).append([item['reason'], item['seq']])
    if list(source['records']) != inventory or source['order'] != ['li_fanwen', 'miyake']:
        raise ValueError('Open columns and inventory must align')
    for r in rows:
        if source['records'][r['code']] != r['cols'][::2]:
            raise ValueError(f"Check source readings at {r['code']}")
    sounds = {}
    candidates = json.loads((ROOT/'data/candidate.json').read_bytes())
    for r in rows:
        r['sources'] = [g for g in glosses if g['code'] == r['code']]
        if not audio:
            continue
        for system, clip in zip(SYSTEMS, r['clips']):
            clip['sounds'] = []
            key = f"{r['n']:02d}_{r['code']}_{system}"
            variant = candidates[key]
            clip['candidate'] = variant['f']
            for file in (audio/(key+'.wav'), audio/(key+'_flat.wav'),
                         audio/Path(variant['file']).relative_to('audio')):
                with wave.open(str(file)) as wav:
                    if ((wav.getframerate(), wav.getsampwidth(), wav.getnchannels()) != (22050, 2, 1)
                            or round(wav.getnframes()*1000/22050) != clip['ms']
                            or len(wav.readframes(wav.getnframes())) != wav.getnframes()*2):
                        raise ValueError(file)
                raw = file.read_bytes()
                clip['sounds'].append(sounds.setdefault(raw, len(sounds)))
            if sha256(raw).hexdigest() != variant['sha256']:
                raise ValueError(f"Unexpected candidate: {file}")
    listening = dict(clips={}, routes={}, other={}, withheld={}, pending={}, lab={}, trail={})
    if audio:
        index = (ROOT/'data/listening.json').read_bytes()
        report = json.loads((ROOT/'reports/recheck.json').read_bytes())
        if sha256(index).hexdigest() != report['index_sha256']:
            raise ValueError('Unverified listening index')
        listening = json.loads(index)
        listening['pending'] = {code: record['forms'] for code, record in report['supplementary_review'].items()
                                if record['state'] == 'unmodelled'}
        first = json.loads((ROOT/'reports/expansion.json').read_bytes())
        listening['withheld'] = {
            code: {side: reason for side, reason in reasons.items()
                   if not listening['routes'][code][int(side)]}
            for code, reasons in first['withheld'].items()}
        for clip in listening['clips'].values():
            raw = (audio/'library'/(clip[0]+'.wav')).read_bytes()
            if sha256(raw).hexdigest() != clip[0]:
                raise ValueError('Damaged library clip: '+clip[0])
            clip[0] = sounds.setdefault(raw, len(sounds))
    listening['ungraded'] = ungraded(source['records'])
    if audio:
        coverage = add_experiments(audio, listening, sounds)
    page = (ROOT/'scripts/reader.html').read_text('utf-8')
    page = page.replace('@@ABX@@', (ROOT/'scripts/abx.js').read_text('utf-8'))
    def safe(data):
        return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    page = (page.replace('@@FONT@@', asset((ROOT/'assets/Tangut.woff2').read_bytes(), 'font/woff2', 'woff2'))
            .replace('@@OFL@@', (ROOT/'assets/OFL.txt').read_text('utf-8'))
            .replace('@@INVENTORY@@', safe(inventory)).replace('@@COMPOSED@@', safe(composed))
            .replace('@@OPEN@@', safe(list(source['records'].values())))
            .replace('@@REVIEW@@', safe(review))
            .replace('@@LISTENING@@', safe(listening))
            .replace('@@COVERAGE@@', f"{coverage:,} 字合成试听" if audio else "无音频版")
            .replace('@@POEM@@', safe(poem))
            .replace('@@DATA@@', safe(rows))
            )
    if destination is None:
        return page.replace('@@AUDIO@@', safe([asset(raw, 'audio/wav', 'wav') for raw in sounds]))
    # Avoid widening the entire embedded ASCII sound bank to a Unicode buffer.
    before, after = page.split('@@AUDIO@@')
    from tempfile import NamedTemporaryFile
    tmp = NamedTemporaryFile(dir=destination.parent, suffix='.tmp', delete=False)
    try:
        with tmp:
            tmp.write(before.encode('utf-8'))
            tmp.write(b'[')
            for i, raw in enumerate(sounds):
                if i:
                    tmp.write(b',')
                tmp.write(safe(asset(raw,'audio/wav','wav')).encode('ascii'))
            tmp.write(b']')
            tmp.write(after.encode('utf-8'))
        Path(tmp.name).replace(destination)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--audio', type=Path, help='Audio tree including candidate WAVs')
    parser.add_argument('--site', type=Path, help='Output directory with lazy media and offline download')
    parser.add_argument('--out', type=Path, default=ROOT/'index.html')
    args = parser.parse_args()
    if args.site:
        if not args.audio or args.site.resolve() == ROOT:
            parser.error('Use --audio audio and a separate site output folder')
        args.site.mkdir(parents=True, exist_ok=True)
        (args.site/'index.html').write_text(render(args.audio, args.site), encoding='utf-8', newline='\n')
        (args.site/'offline.html').write_bytes((ROOT/'index.html').read_bytes())
    else:
        render(args.audio, destination=args.out)
