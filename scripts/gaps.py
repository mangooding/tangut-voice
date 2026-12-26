"""Create a review queue for silent heads from open columns only."""
import csv
from io import StringIO
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def queue():
    bank = json.loads((ROOT/"data/listening.json").read_bytes())
    review = json.loads((ROOT/"reports/recheck.json").read_bytes())
    readings = json.loads((ROOT/"data/open-readings.json").read_bytes())["records"]
    reasons = json.loads((ROOT/"reports/expansion.json").read_bytes())["withheld"]
    buf = StringIO()
    writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
    writer.writerow(["code", "字", "li_fanwen", "li_status", "miyake", "mi_status",
                     "kychanov", "nishida", "sofronov", "下一步"])
    silent = [k for k, v in bank["routes"].items() if not any(v) and k not in bank["other"]]
    if silent != review["silent"]:
        raise ValueError("Withheld heads do not match final review")
    for k in silent:
        li, mi = readings[k]
        ext = review["supplementary_review"].get(k, {}).get("forms", {})
        stage = "核其他体系转写" if ext else ("校订残缺原栏" if li or mi else "寻找新来源")
        writer.writerow([k, chr(int(k[2:],16)), li, reasons[k]["0"], mi, reasons[k]["1"],
                         ext.get("kychanov"), ext.get("nishida"), ext.get("sofronov"), stage])
    return buf.getvalue()


if __name__ == "__main__":
    (ROOT/"reports/silent.tsv").write_bytes(queue().encode("utf-8"))
