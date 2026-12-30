"""Confirm whether pt:R2 holds the onset constant across all four nuclei."""
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.medial6 import ROOT, DIR, initialize, digest, probe, describe, compare, positive, write_json


def run():
    DIR.mkdir(parents=True, exist_ok=True)
    setup = initialize()
    for path in ("docs/r6-plan.md","docs/medial6-plan.md","scripts/medial6.py","reports/medial6.json",
                 "scripts/six_audio.py","scripts/windows_abx.py","scripts/r6.py"):
        setup["source_sha256"][path] = digest((ROOT/path).read_bytes())
    rows,tests = {},[]
    for stem in "mlr":
        for v in ("e","ẽ","je","jẽ"):
            control = "R2" if stem=="r" else stem
            raw,r = probe("pt",control+v.replace("e","'e").replace("̃","~"),stem+v)
            if raw:
                r.update(describe(raw))
            rows[stem+v] = r
        for feature,p,q in [("j","je","e"),("j","jẽ","ẽ"),("nasal","ẽ","e"),("nasal","jẽ","je")]:
            a,b = rows[stem+p],rows[stem+q]
            trials = (positive(a,b,lambda x,y: compare(x,y,feature)) if "file" in a and "file" in b
                      else {"missing":True,"passed":False})
            tests.append(dict(a=stem+p,b=stem+q,feature=feature,**trials))
    passed = all(t["passed"] for t in tests)
    write_json(ROOT/"reports/r6.json",dict(setup=setup,rows=rows,tests=tests,passed=passed))
    print(passed,[(k,r["ipa"],r["issues"]) for k,r in rows.items() if k.startswith("r")])
    print([t.get("actual") for t in tests[-4:]])


if __name__=="__main__":
    run()
