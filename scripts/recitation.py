"""Recover the four-line trial translation from the supplied MP3, without re-encoding."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import unicodedata

if __package__:
    from .inventory import ROOT, LIST, checked
    from .catalog import INPUTS
else:
    from inventory import ROOT, LIST, checked
    from catalog import INPUTS

MP3 = "recordings/将进酒-西夏语男声试诵.mp3"
HASH = "4b592cb5e446288dc8e7bf1751203d5cba4bf80640e8cb4548124105740abd8a"


def extract():
    checked(ROOT/MP3, HASH)
    meta = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags=lyrics,comment,title",
        "-of", "json", str(ROOT/MP3)]))["format"]
    labels = meta["tags"]["lyrics"]
    valid = set(LIST.read_text().splitlines())
    lines = []
    for block in labels.strip().split("\n\n"):
        cn, text, phonetic = block.splitlines()
        tokens = []
        for group, (chars, syllables) in enumerate(zip(text.split("　"), phonetic.split("　"), strict=True), 1):
            for char, label in zip(chars, syllables.split(), strict=True):
                code = f"U+{ord(char):05X}"
                if code not in valid:
                    raise ValueError(code)
                tokens.append(dict(group=group, char=char, code=code, label=label))
        lines.append(dict(original=cn, text=text, transcription=phonetic, tokens=tokens))
    return dict(file=MP3, sha256=HASH, seconds=float(meta["duration"]),
                comment=meta["tags"]["comment"], lines=lines)


def normalize(label):
    return unicodedata.normalize("NFC", label.translate(str.maketrans("¹²", "12")))


def review(rec):
    file = "synthesis/entries.json.gz"
    raw = checked(ROOT/file, INPUTS[file][1])
    entries = json.loads(gzip.decompress(raw))
    col = entries["systems"].index("gong_xun_202411")
    gx = {row[0]:row[7][col] for row in entries["rows"]}
    tokens = [t for line in rec["lines"] for t in line["tokens"]]
    conflicts = [i for i, t in enumerate(tokens, 1)
                 if normalize(t["label"]) != normalize(gx.get(t["char"], ""))]
    return dict(field="gong_xun_202411", input_sha256=hashlib.sha256(raw).hexdigest(),
                comparison="NFC, superscript 1/2 converted to ASCII, one-based token indices",
                tokens=len(tokens), distinct=len({t["char"] for t in tokens}),
                mismatches=conflicts, audio_aligned=False)


if __name__ == "__main__":
    rec = extract()
    rec["review"] = review(rec)
    print(rec["review"])
    (ROOT/"data/recitation.json").write_bytes((json.dumps(rec, ensure_ascii=False, indent=2)+"\n").encode())
