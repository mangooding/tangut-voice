"""Derive a code list from the immutable source. Never infer membership by range."""
import csv
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = "3c71b5020a42d712e45be0f770949ae13aecdc03"
URL = f"https://raw.githubusercontent.com/mangooding/tangut-atlas/{REF}/data/inventory.tsv"
DIGEST = "86d305f4e499730c24ba9856ede7f9c4ea3ffaf3a533a186995b3bb6305ce830"
LIST = ROOT / "data/inventory.txt"


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    return raw


def extract(raw):
    table = csv.DictReader(raw.decode("utf-8-sig").splitlines(), delimiter="\t")
    codes = []
    for row in table:
        if len(row["字"]) != 1 or row["码位"] != f"U+{ord(row['字']):05X}":
            raise ValueError(f"Code/character mismatch at row {table.line_num}")
        codes.append(row["码位"])
    if len(codes) != 6177 or len(set(codes)) != len(codes):
        raise ValueError("Incomplete or duplicate inventory")
    return codes


if __name__ == "__main__":
    codes = extract(checked(ROOT / "private/inventory.tsv", DIGEST))
    LIST.write_bytes(("\n".join(codes) + "\n").encode("ascii"))
    print(len(codes), sha256(LIST.read_bytes()).hexdigest())
