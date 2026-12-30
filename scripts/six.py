"""Publish only independently supported readings after the acoustic gates."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import io

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/"reports"
INPUTS = ["scripts/"+x+".py" for x in ("six","audit6","nishida6","sofronov6","tense6",
                                     "six_audio","medial6","r6","windows6","transfer6","segments","breathy","tense","onset5","windows_abx")]
INPUTS += ["reports/"+x for x in ("fifth.json","silent-fifth.tsv","secondary-sources.tsv","nishida6.tsv",
                                  "sofronov6.tsv","clauson6.tsv","audit6.json","tense6.json",
                                  "six-audio.json","medial6.json","r6.json","windows6.json","transfer6.json")]
INPUTS += ["docs/"+name+"-plan.md" for name in ("six","tense6","medial6","r6","transfer6")]
NOTES = {
    "𗉒":"西田栏自带疑标。West 据《掌中珠》两版校勘，认为 1935 年本误写了 𗉝。两书沿用同一误写，不能相互证实。",
    "𗏍":"西田下点标紧元音。ts 加 h 近似送气，以频谱调整和缩短有声段模拟紧张，未标调。",
    "𗏧":"索氏 ꞏ 有声门起音旁证，但下点见于 61、80 两韵。小循环未定，不移用西田紧张规则。",
    "𗤗":"索氏晚表第 68 韵。z̀ 的实现有争议，下点所标的小循环尚未建模。保留调类 2。",
    "𗨟":"克氏栏自带疑标。检到韵书字位，未见完整反切，不采用同组字的音。",
    "𗩺":"气尾通过。加 w 后反而短了 40 毫秒，且一个频率上限下 F2 下降不足，未通过合口检验。",
    "𗫘":"索氏介音可按 j 试验，ŋjə 组合未通过对照。下点的小循环也未落实。",
    "𗫝":"w 对照通过，帽号还标二等。晚表 9、13 两韵同写，不能删除帽号或添读韵尾。",
    "𗬽":"按西田栏把 ǐ 近似为 j，保留鼻化，不补调。首轮引擎会改变 r，改用 R2 固定起音。克氏原录另存。",
    "𗭰":"索氏早表 92、晚表 72 和 92 有同式。下点不指定唯一发声方式，z̀ 也有异解。",
    "𗷰":"克氏原录带问号。调类数字不足以消除音段疑标。",
    "𗾰":"西田栏保留括号和疑标，不取去标后的同形串。",
    "𘀱":"索氏晚表第 70 韵。不能把 z̀ 自动当作普通 z，下点的小循环未建模。",
    "𘅦":"索弗罗诺夫 2012 年重述旧介音为 j 型。按这一解释合成 nje，不取同串字的调类。",
    "𘎂":"西田 ᴛ 不能自动等同 t。克劳森第 2660 条还对应 𗕈，不能共用其读音。",
    "𘑃":"索氏第 75、105 韵同形。末 n 与鼻化两解并存，下点不能单独排除其中一解。",
    "𘑷":"克氏字首缺文。不能按韵部及末位 2 推定起音。",
    "𘒠":"克、西、索三栏字首不同。索氏候选 ʑjuo 的清浊对照通过，去掉 j 或 u 后的对照未通过。",
    "𘝩":"气尾通过。加 n 后首有声帧仅提前约 12 毫秒，低于 15 毫秒门槛。合口测量还有反向结果。",
    "𘎅":"West 记克劳森第 675 条与第 1189 条的 𘎌 为异体。保留两个码位，不移读。"
}


def need(x,detail):
    if not x:
        raise ValueError(detail)


def load(name):
    return json.loads((REPORT/(name+".json")).read_bytes())


def rows(name):
    return list(csv.DictReader(io.StringIO((REPORT/(name+".tsv")).read_text(encoding="utf-8-sig")),delimiter="\t"))


def tsv(rows):
    s = io.StringIO()
    writer = csv.DictWriter(s, list(rows[0]),delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return s.getvalue().encode()


def fingerprint(path):
    return sha256((ROOT/path).read_bytes()).hexdigest()


def review():
    audit,prev = load("audit6"),load("fifth")
    a,m,r = load("six-audio"),load("medial6"),load("r6")
    for src in (a,m,r):
        for path,h in src["setup"]["source_sha256"].items():
            need(fingerprint(path)==h,path)
    specs = {
        "𗏍":("nishida","tshị","es:tsh'i + tense-v1",a["tense"]["passed"],
             a["tense"]["cases"]["tshi"]["test"]["files"]["D"]),
        "𘅦":("sofronov","nɪ̭e","es:nj'e",m["passed"]["e"],m["rows"]["es:nje"]),
        "𗬽":("nishida","rǐẽ","pt:R2j'e~",r["passed"],r["rows"]["rjẽ"])
    }
    clause = {x["code"]:x["定位"] for x in rows("clauson6")}
    need(len(clause)==54 and clause.keys()<=audit["heads"].keys(),"Clauson scope")
    queue = rows("silent-fifth")
    need([x["code"] for x in queue]==prev["silent"] and len(queue)==len(audit["heads"]),"queue")
    silent,secondary,changes,study = [],[],{},{}
    for row in queue:
        code,ch = row["code"],row["字"]
        entry = audit["heads"][code]
        forms = entry["forms"]
        reason = NOTES.get(ch,row["说明"])
        if entry["code_conflicts"]:
            reason += " 韵书表字形与码位不一致，排除冲突记录。"
        if ch in specs:
            system,form,key,passed,clip = specs[ch]
            need(forms[system]==form and "?" not in form and passed and not clip.get("issues",clip.get("gate")),code)
            rev = audit["revisions"][system]
            changes[code] = dict(ref=row["来源索引"],reading=[system,form,key,rev],
                                 reason=reason,source=f"https://en.wiktionary.org/w/index.php?oldid={rev}",
                                 sha256=clip["sha256"])
        else:
            row["说明"] = reason
            silent.append(row)
        if forms:
            need(ch in NOTES,ch)
            study[code] = reason
            for system,form in forms.items():
                adopted = code in changes and changes[code]["reading"][0]==system
                secondary.append(dict(code=code,字=ch,体系=system,原录=form,oldid=audit["revisions"][system],
                                      疑标=int("?" in form),单字试读="采用" if adopted else "保留原录",字头核查=reason))
    need(len(study)==19 and len(secondary)==22 and len(changes)==len(specs),"secondary forms")
    output = {"silent-six.tsv":tsv(silent),"secondary-six.tsv":tsv(secondary)}
    hashes = {k:fingerprint(k) for k in INPUTS}
    hashes.update({"reports/"+k:sha256(v).hexdigest() for k,v in output.items()})
    data = dict(hashes=hashes,playable=prev["playable"]+len(changes),new=changes,
                silent=[x["code"] for x in silent],study=study,clauson=clause)
    return data,output


def apply(bank,verified,prior_count):
    report = load("six")
    for k,h in report["hashes"].items():
        need(fingerprint(k)==h,k)
    need(prior_count+len(report["new"])==report["playable"],"coverage")
    a,m,r = load("six-audio"),load("medial6"),load("r6")
    groups = a["onsets"]
    windows = load("windows6")
    for path,h in windows["hashes"].items():
        need(fingerprint(path)==h,path)
    bank["onsets"] = {}
    for key,g in groups["samples"].items():
        data = {}
        for name,items in g.items():
            need(all(not it["issues"] for it in items),key)
            fold = groups["folds"][key]
            clips = [windows["rows"][f"{key}:{name}:{i}"] for i in range(2)]
            need(all(x["source"]==y["sha256"] for x,y in zip(clips,items)),key)
            data[name] = dict(sounds=[verified(x) for x in items],window=[verified(x) for x in clips],
                              before=fold["base"]["tests"][name]["state"],
                              after=fold["residual"]["tests"][name]["state"])
        bank["onsets"][key] = data
    for k,item in load("tense6")["pairs"].items():
        bank["lab"][k]["retest"] = [round(item["shift_ms"],2),item["published_AD"]["n_drop"],
                                   item["spectral"]["AD"]["n_drop"]]
    transfer = load("transfer6")
    example = transfer["sets"]["it:e"]
    bank["transfer"] = {}
    for pair in ("Ng","Nd","Nb","ng"):
        items = [example["items"][c] for c in pair]
        need(not any(x["issues"] for x in items),pair)
        bank["transfer"][pair] = dict(sounds=[verified(x) for x in items],
                                     state=example["tests"]["residual"][pair]["state"])
    bank["six"] = {}
    bank["clauson"] = report["clauson"]
    bank["lookups"] = {}
    for code,item in load("audit6")["heads"].items():
        lines = [f"{label} {value}" for loc in item["lookup"] for label,value in
                 zip(("同音甲","同音乙","文海"),loc[1:]) if value]
        if lines:
            bank["lookups"][code] = " · ".join(lines)
        if item["forms"]:
            bank["six"][code] = dict(reason=report["study"][code],tracks=[])
    for row in rows("silent-six"):
        bank["trail"][row["code"]]["reason"] = row["说明"]
    tense = a["tense"]["cases"]
    t = tense["tshi"]["test"]["files"]
    j = m["rows"]
    nasal = r["rows"]
    def panel(code,title,items,detail):
        bank["six"][code].update(title=title,tracks=[[label,verified(clip)] for label,clip in items],detail=detail)
    panel("U+173CD","送气与紧张标记",
          [("ts · 不加 h",tense["tsi"]),("tsh · 基线",t["A"]),("只调频谱",t["B"]),
           ("只改收尾",t["C"]),("两项合用",t["D"])],
          "加入 h 后起音到首有声帧延长约 58 ms。合用时 50 ms 窗 H1−H2 下降 6.02 dB，有声跨度缩短 20%。")
    panel("U+18166","介音 j", [("ne",j["es:ne"]),("nje",j["es:nje"])],
          "加入介音后延长约 30 ms。三种分析上限下，前段 F2 的上四分位数升高 455–467 Hz。")
    panel("U+17B3D","介音与鼻化",[(s,nasal[s]) for s in ("re","rje","rẽ","rjẽ")],
          "末两段有鼻化标记。加入鼻化后，中心低频功率比增加 3.46 和 3.13 dB。单凭频带变化不能确认鼻化。")
    for code,(clip,ipa) in {"U+173CD":(t["D"],tense["tshi"]["ipa"]),
                           "U+18166":(j["es:nje"],j["es:nje"]["ipa"]),
                           "U+17B3D":(nasal["rjẽ"],nasal["rjẽ"]["ipa"])}.items():
        rec = report["new"][code]
        system,form,key,_ = rec["reading"]
        need(not any(bank["routes"][code]) and code not in bank["other"] and key not in bank["clips"]
             and clip["sha256"]==rec["sha256"] and bank["pending"][code][system]==form,code)
        del bank["pending"][code][system]
        if not bank["pending"][code]:
            del bank["pending"][code]
        met = clip["metrics"]
        bank["clips"][key] = [verified(clip),ipa,met["ms"],met["start_hz"],met["end_hz"]]
        bank["other"][code] = rec["reading"]
        bank["trail"][code].update(rec)
    return report["playable"]


if __name__=="__main__":
    result,files = review()
    for name,raw in files.items():
        (REPORT/name).write_bytes(raw)
    (REPORT/"six.json").write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode())
    print(result["playable"],len(result["silent"]),list(result["new"]))
