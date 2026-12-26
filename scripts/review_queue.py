"""Materialize a public per-head disposition ledger, distinct from the 171-head baseline."""
import csv
from io import StringIO
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def tables():
    report = json.loads((ROOT/"reports/recovery.json").read_bytes())
    frozen = list(csv.DictReader((ROOT/"reports/silent.tsv").read_text("utf8").splitlines(),delimiter="\t"))
    if [r["code"] for r in frozen] != list(report["records"]):
        raise ValueError("Recovery audit does not cover original queue")
    result = {}
    for group,path in [("silent","silent-current.tsv"),("new","recovered.tsv")]:
        buf = StringIO()
        w = csv.writer(buf,delimiter="\t",lineterminator="\n")
        w.writerow(["code","字","来源索引","原分组","李栏","三宅栏","克","西","索","补音来源","采用转写","控制码","说明","定位"])
        for item in frozen:
            k = item["code"]
            if k not in report[group]:
                continue
            r = report["records"][k]
            reading = r.get("reading",["","",""])
            w.writerow([k,item["字"],r["ref"],r["group"],item["li_fanwen"],item["miyake"],
                        item["kychanov"],item["nishida"],item["sofronov"],*reading[:3],
                        r["reason"],r.get("source",report["inputs"]["TangutSources-18.txt"][0])])
        result[path] = buf.getvalue().encode("utf8")
    return result


if __name__=="__main__":
    for file,raw in tables().items():
        (ROOT/"reports"/file).write_bytes(raw)
