"""Apply the fourth review over the immutable open/recovery snapshots."""
import csv
import io
import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ("scripts/fourth.py", "docs/fourth-plan.md", "reports/recovery.json",
          "data/open-readings.json", "data/listening.json", "reports/silent-current.tsv",
          "reports/primary-followup.tsv", "reports/primary-followup.json", "reports/editions.tsv",
          "reports/edition-audio.json", "reports/rhyme70.json", "reports/nasal.json", "reports/tense.json",
          "reports/abx-windows.json", "reports/abx-duration.json")


def load(name):
    return json.loads((ROOT/name).read_bytes())


def rows(name):
    with (ROOT/"reports"/name).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src, delimiter="\t"))


def require(condition, name):
    if not condition:
        raise ValueError(name)


def ungraded(forms):
    result = {}
    for row in rows("primary-followup.tsv"):
        k = row["code"]
        require(forms[k][1] == row["flattened"] and row["grade_status"] == "unknown"
                and row["raw"] == row["superscript"]+row["segment"]+"<sub>?</sub>", k)
        result[k] = row["raw"]
    require(len(result)==93 and set(result)=={k for k,(_,s) in forms.items() if s and "<sub>?" in s},
            "unknown grade mismatch")
    return result


def audit():
    prior = load("reports/recovery.json")
    bank = load("data/listening.json")
    forms = load("data/open-readings.json")["records"]
    unknown = ungraded(forms)
    require(not any(bank["routes"][k][1] for k in unknown), "unreviewed grade in audio")
    probe = load("reports/edition-audio.json")
    figure = load("reports/rhyme70.json")
    hashes = {k:sha256((ROOT/k).read_bytes()).hexdigest() for k in INPUTS}
    for name, expected in probe["setup"]["source_sha256"].items():
        require(sha256((ROOT/name).read_bytes()).hexdigest()==expected,name)
    require(hashes["docs/fourth-plan.md"]==figure["plan"] and
            sha256((ROOT/"scripts/rhyme70.py").read_bytes()).hexdigest()==figure["script"],"figure")
    require(not figure["result"]["passed"] and not figure["control"]["passed"],"revisit alignment")
    context = {}
    def add(code, title, lines, note, doc="fourth", tracks=None, paired=False, search=""):
        require(code in prior["silent"] and code not in context, code)
        context[code] = dict(title=title, lines=lines, note=note, doc=doc,
                             tracks=tracks or [], paired=paired,
                             search=" ".join([search]+[line[0] for line in lines]))
    editions = rows("editions.tsv")
    reasons = {"U+187ED":"补遗印作 6074，校为 6075。y 的音值仍待核。",
               "U+187EE":"补遗的附标模糊，ź 是暂录。不能确定两种写法代表不同的声母。",
               "U+187EF":"两版均见末 k。135 Hz 合成对照通过元音测量，不能据此裁定哪一版正确。"}
    require(probe["passed"] and len(editions)==6,"review 6077")
    for code, reason in reasons.items():
        a,b = [r for r in editions if r["code"]==code]
        require(a["版本"]+b["版本"]=="AB" and a["校勘编号"]==b["校勘编号"],code)
        tracks = []
        if code=="U+187EF":
            for tag, row, clip in zip(("论文","补遗"),(a,b),probe["pairs"]["tsjw"]["items"]):
                require(not clip["issues"] and clip["target"]==row["工作转写"]==clip["ipa"].replace("ˈ",""),code)
                tracks.append([tag+" "+clip["target"], [clip["sha256"]]])
        lines = [[label+"　"+r["工作转写"],r["影印定位"],"印刷页 "+r["印刷页"]]
                 for r,label in ((a,"论文"),(b,"补遗"))]
        add(code, "李范文 2012 · "+a["校勘编号"]+" 两版对读",lines,reason,"editions",tracks,
            bool(tracks),a["校勘编号"])
    def reference(chars, side):
        result = []
        for ch in chars:
            k = f"U+{ord(ch):X}"
            key = bank["routes"][k][side][0]
            result.append(bank["clips"][key][0])
        return result
    tn = prior["inputs"]["tn42.pdf"][0]
    for code,chars,page in (("U+187F0","𘄍𗱽𘃜",17), ("U+187F2","𗍣𗱽𘃜",34)):
        lines = [[chars,tn+"#page="+str(page),"居庸关东壁"]]
        tracks = []
        for side,label in enumerate(("李范文","三宅")):
            line = "　".join(forms[f"U+{ord(ch):X}"][side] for ch in chars)
            lines.append([label+"　"+line])
            tracks.append([label+"逐字听",reference(chars,side)])
        add(code,"异文分写 · 逐字对照", lines,
            "分写见另一处文献。播放三个单字，中间保留停顿。两组分写在三宅简读下共用波形，无法检验等别差异。","abbreviations",tracks)
    require(reference("𘄍𗱽𘃜",1)==reference("𗍣𗱽𘃜",1) and
            reference("𘄍𗱽𘃜",0)!=reference("𗍣𗱽𘃜",0),"abbreviations")
    add("U+187F3","合写存疑", [["𗙕𘟳",tn+"#page=28","原卷图 19"]],
        "仅见一例。可能抄误或有意缩写，不能照搬 𘟲 的分写字序。","abbreviations")
    earlier = prior["inputs"]["n4724.pdf"][0]
    def palm(code, token, chars, page, reason):
        lines = [[token,prior["records"][code]["source"],"N5217R"],
                 ["原校读",earlier+"#page="+str(page),"N4724"]]
        for ch in chars:
            k = f"U+{ord(ch):X}"
            lines.append([ch+"　"+" / ".join(forms[k])])
        add(code,"《掌中珠》· 替字对照",lines,reason,
            tracks=[["李栏 "+ch,reference(ch,0)] for ch in dict.fromkeys(chars)])
    for c in ("U+18039","U+1803A"):
        require(forms[c]==["khja2","kha4"] and bank["routes"][c]==bank["routes"]["U+18039"],c)
    palm("U+18D0F","麽竭 · 竭 (khja²)","𘀹𘀺",20,
         "两替字在各栏内同音，李栏共用波形。West 的括注限此词位，原提案还提出专用注音字的可能。这里只播放替字。")
    palm("U+18D10","騰蛇 · 蛇","𗵆𗛐",17,
         "候选替字的转写不一致，另一版本该处残损。两条李栏样音使用不同音库，不能隔离单一差异。")
    palm("U+18D11","㘅鐵 · 㘅","𗱔",13,
         "仅一项可用的替字读法。保留异体与专字之疑，不把替字音归给本字。")
    add("U+187FA","反切与同音组", [["反切　𗑓 𗜜",prior["records"]["U+187FA"]["source"],"N5217R"],
        ["同组　𗕧 𗜻 𗷔"]],"仅听同组参照字。经文反切与同组材料未能统一，不按多数决定本字读音。",
        tracks=[["𗕧 dwu2",reference("𗕧",0)],["𗷔 twu1",reference("𗷔",0)]])
    add("U+18D16","丁本 73b · 图版定位", [["𘚈 𗜦",prior["records"]["U+18D16"]["source"],"N5217R 图 33"],
        ["𘚈 𗊏",prior["inputs"]["n5286.pdf"][0]+"#page=7","另字 𘴞 · N5286"]],
        "两份提案涉及不同字头。图框定位未过留出检验，不能据此移植反切或调类。")
    add("U+18D1D","字典原注", [["聲韻不詳",prior["records"]["U+18D1D"]["source"],"N5286 图 1"]],
        "识字有分歧，字典未给声韵。")
    silent = rows("silent-current.tsv")
    require([r["code"] for r in silent] == prior["silent"],"prior order")
    for row in silent:
        code = row["code"]
        if code in context:
            row["说明"] = context[code]["note"]
        if code in unknown:
            row["三宅栏"] = unknown[code]
            row["说明"] = ("等别未定，原上标不作等别。"+
                         (row["说明"] if row["说明"]!="仅余调等或问号" else "音段有缺文。"))
    out = io.StringIO()
    writer = csv.DictWriter(out,list(silent[0]),delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(silent)
    result = dict(hashes=hashes, context=context, unknown_grade=len(unknown),
                  unknown_in_queue=len(set(unknown)&set(prior["silent"])),
                  playable=prior["playable"],silent=prior["silent"],new=[])
    return result,out.getvalue()


def attach(bank,verified,nasal,tense):
    result = load("reports/fourth.json")
    for path,h in result["hashes"].items():
        require(sha256((ROOT/path).read_bytes()).hexdigest()==h,path)
    original = load("data/listening.json")
    clips = {entry[0]:bank["clips"][k][0] for k,entry in original["clips"].items()}
    for clip in load("reports/edition-audio.json")["pairs"]["tsjw"]["items"]:
        clips[clip["sha256"]] = verified(clip)
    bank["context"] = result["context"]
    for item in bank["context"].values():
        for _,ids in item["tracks"]:
            ids[:] = [clips[h] for h in ids]
    for row in rows("silent-fourth.tsv"):
        bank["trail"][row["code"]]["reason"] = row["说明"]
    abx = bank["abx"] = []
    windows = load("reports/abx-windows.json")["groups"]
    durations = load("reports/abx-duration.json")["groups"]
    def pair(family,name,labels,items):
        indices = [verified(i) for i in items]
        require(len(set(indices))==2,labels)
        hashes = [i["sha256"] for i in items]
        pair = windows[family][name]
        require(pair["test"]["eligible"] and not pair["negative"]["eligible"] and
                [r["source"] for r in pair["items"]]==hashes,name)
        abx.append(dict(family=family,labels=labels,sounds=indices,hashes=hashes,
                        stable=durations[family][name]["active"]["stable"],
                        window=dict(sounds=[verified(i) for i in pair["items"]],
                                    hashes=[r["sha256"] for r in pair["items"]])))
    for name,group in nasal["library"]["pairs"].items():
        items = group["items"]
        pair("ng",name,[r["ipa"]+" ("+r["voice"]+")" for r in items],items)
    for name,p in tense["pairs"].items():
        if p["eligible"]:
            pair("tense",name,[name+" 基线", name+" 两项合用"],[p["records"][k] for k in "AD"])
    require(len(abx)==22,"ABX count")
    return result["playable"]


if __name__=="__main__":
    report,tsv = audit()
    (ROOT/"reports/fourth.json").write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode())
    (ROOT/"reports/silent-fourth.tsv").write_bytes(tsv.encode())
    print(report["playable"], len(report["silent"]),len(report["context"]),report["unknown_in_queue"])
