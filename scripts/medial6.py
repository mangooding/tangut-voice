"""Single-factor controls. See docs/medial6-plan.md before interpreting."""
from pathlib import Path
import sys
import numpy as np

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.six_audio import ROOT, DIR, timing, probe, positive, decode, initialize, digest, sr, write_json, voiced


def describe(raw):
    snd = decode(raw)
    ts,_ = voiced(snd)
    left,length = ts[0],ts[-1]-ts[0]
    levels = []
    for q in (.45,.50,.55):
        center = round((left+q*length)*sr)
        half = round(.025*sr)
        x = snd.values[0,center-half:center+half]
        p = abs(np.fft.rfft(x*np.hanning(len(x)),4096))**2
        f = np.fft.rfftfreq(4096,1/sr)
        levels.append(float(10*np.log10(p[(170<=f)&(f<=340)].sum()/p[(350<=f)&(f<=950)].sum())))
    model = {}
    for limit in ("4500","5000","5500"):
        formant = snd.to_formant_burg(.005,5,int(limit),.025,50)
        model[limit] = {}
        for key,k,lo,hi,pct in [("j",2,.10,.45,.75),("u",1,.35,.65,.25),("w",2,.10,.45,.25)]:
            values = [formant.get_value_at_time(k,t) for t in formant.xs() if lo<=(t-left)/length<=hi]
            data = [v for v in values if np.isfinite(v)]
            model[limit][key] = dict(n=len(data),hz=float(np.quantile(data,pct)) if len(data)>=5 else None)
    return dict(**timing(raw), bands_dB=levels, formants=model)


def compare(a,b,k):
    if k=="voiced":
        lag = b["lag_ms"]-a["lag_ms"]
        return dict(earlier_ms=lag,passed=lag>=15)
    if k=="nasal":
        change = float(np.median(a["bands_dB"])-np.median(b["bands_dB"]))
        return dict(delta_dB=change, passed=change>=2)
    diff = {}
    for limit,v in a["formants"].items():
        one,two = v[k]["hz"],b["formants"][limit][k]["hz"]
        diff[limit] = None if None in (one,two) else (one-two)*(1 if k=="j" else -1)
    ms = (a["samples"]-b["samples"])*1000/sr
    return dict(growth_ms=ms, directed_Hz=diff,
                passed=ms>=15 and all(v is not None and v>=(40 if k=="u" else 80) for v in diff.values()))


def run():
    DIR.mkdir(exist_ok=True,parents=True)
    setup = initialize()
    for path in ("docs/medial6-plan.md","scripts/medial6.py","scripts/six_audio.py","scripts/windows_abx.py"):
        setup["source_sha256"][path] = digest((ROOT/path).read_bytes())
    rows,tests = {},{}
    def sample(voice,target):
        key = voice+":"+target
        if key not in rows:
            ph = target.translate(str.maketrans({"ŋ":"N","ʑ":"Z;","ɕ":"S;","ə":"@","r":"R","̃":"~"}))
            p = next(i for i,c in enumerate(ph) if c in "aeiuo@")
            raw,row = probe(voice,ph[:p]+"'"+ph[p:],target)
            if raw:
                row.update(describe(raw))
            rows[key] = row
        return key

    def check(group,k,voice,a,b):
        key,ref = sample(voice,a),sample(voice,b)
        x,y = rows[key],rows[ref]
        trials = (positive(x,y,lambda u,v:compare(u,v,k)) if "file" in x and "file" in y
                  else {"passed":False,"missing":True})
        tests.setdefault(group,[]).append(dict(a=key,b=ref,feature=k,**trials))

    for vowel,stems in (("e","mln"),("ə","mnŋ")):
        for stem in stems:
            check(vowel,"j","es",stem+"j"+vowel,stem+vowel)
    for stem in ("l","d","ld"):
        check("we","w","fr",stem+"we",stem+"e")
    for stem in "mlr":
        for v in ("e","ẽ"):
            check("nose","j","pt",stem+"j"+v,stem+v)
        for v in ("e","je"):
            check("nose","nasal","pt",stem+v+"̃",stem+v)
    for v in ("ja","ji","ju","juo"):
        check("juo","voiced","es","ʑ"+v,"ɕ"+v)
    for stem in "nɕʑ":
        check("juo","u","es",stem+"juo",stem+"jo")
        check("juo","j","es",stem+"juo",stem+"uo")
    passed = {g:all(t["passed"] for t in group) for g,group in tests.items()}
    write_json(ROOT/"reports/medial6.json",dict(setup=setup,rows=rows,tests=tests,passed=passed))
    print("QA",[(k,r["issues"],r["ipa"]) for k,r in rows.items() if r["issues"]])
    for g,group in tests.items():
        print(g,passed[g],[(t["a"],t["feature"],t["passed"]) for t in group])
    print("nje",tests["e"][-1]["actual"])


if __name__=="__main__":
    run()
