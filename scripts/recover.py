"""Audit the frozen 171 heads. Publish selected findings, never mixed-source fields."""
import csv
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.build import ROOT
from scripts.gaps import queue

SOURCES = {
    "TangutSources-18.txt": ("https://www.unicode.org/Public/18.0.0/ucd/TangutSources.txt",
        "ae440bd9bba89b2610cfe6b498ac462d2763dd32bfead8ac30d32988b5b67a27"),
    "character-info.json.gz": ("https://raw.githubusercontent.com/mkpoli/ids-input/e6973384cf9ffc838ab0fb329521494bd340dffd/data/character-info.json.gz",
        "2c202bc9603614eb8a9ab359cb4f4f5e7ef9161111d88bf403626b76b7cb5c02"),
    "n4724.pdf":("https://unicode.org/L2/L2016/16095-n4724-tangut.pdf",
        "4c5a7f3eab9e8032432b0a1a61f71c05395a9d2c0444ee221dce429f1ed737b9"),
    "tn42.pdf":("https://www.unicode.org/notes/tn42/tn42-2.pdf",
        "da5b91b0f1963e131bc1743e07ae87405a2083c5d493babb834bea6013e78539"),
    "n5217.pdf":("https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf",
        "0b05192c5d68e7a4be0fa64fd0d0e0ffadfc5584b09a35a87f8609a290ccd2f8"),
    "n5286.pdf":("https://www.unicode.org/wg2/docs/n5286_TwoTangutIdeographs.pdf",
        "38d47b4182e626ea77fefc7451473927a42245a389bc8fff389e04060fd19979"),
    "n5303.pdf":("https://www.unicode.org/wg2/docs/n5303-additionalTangut.pdf",
        "5abc963208d4df35f2555c155fd79586bc33f0efc4bf234843f73d40c0eeaa5c"),
    "n5314.pdf":("https://www.unicode.org/L2/L2025/25165-wg2-n5314.pdf",
        "e36f695b69f20936e703f141be72e9328402c7347d6ecec67717fb41c84b1ddf"),
}
# Manually reviewed transcriptions. No inference from shape or modern translations.
SECONDARY = {
    "17266":("sofronov","phi","es:ph'i","ph 以 p+h 近似。10 个同式字三宅均为 phi4，未从李栏补入 j。"),
    "173CC":("sofronov","lde","en:ld'e","保留 ld 两段。es 音库读成 lð，复验改用 en。未按其他体系简化为 l。"),
    "185B2":("sofronov","lde","en:ld'e","与 U+173CC 同串。保留 ld 两段，采用通过复验的 en 音库。"),
    "17462":("sofronov","li̭a","es:lj'a","介音 i̭ 暂用 j。10 个同式字的李栏均见 lja 骨架。"),
    "1754A":("sofronov","tshweɯ","es:tshw'ew","4 个同式字两栏均见 tshwew 骨架。末 ɯ 用 w、送气用 h 近似，两项仍有损失。"),
    "18148":("sofronov","lhə1","es:hl'@","5 个同式字均见 lhə 骨架。用 hl 近似 lh，未判定边音性质。"),
    "183F5":("kychanov","śi̯a2","es:S;j'a","ś 用 ɕ，i̯ 用 j。5 个完全同串的例字。保留李栏和三宅栏缺首的原串。"),
}
# Name, page, display, string in open-column notation for cross-check, reference heads, note.
BOOKS = {
    "187F1":("tn42",19,"ku","ku","","据 UTN 42 第 19–23 页分字讨论，试读 𘟱 的 ku。另有克氏不同构拟。勿和 𘌇 混同。"),
    "187FB":("n5217",16,"nja²","nja2","𘔚𘁂","《金光明最胜王经》卷四，图 10。West 按 𘔚𘁂 反切。"),
    "187FC":("n5217",17,"sja²","sja2","𗡱𘁂","《金光明最胜王经》卷六，图 11。West 按 𗡱𘁂 反切。"),
    "18D0C":("n5217",26,"phji¹ / phji²","phji","𗉣","图 21，同音组只取共同音段，调类未决。作者另提形误可能，疑似字的读法与本组不合。送气用 h 近似。"),
    "18D0D":("n5217",27,"lu¹ / lu²","lu","𘛃","图 22，同音组支持共同音段 lu，未在两个调类间作选择。"),
    "18D1C":("n5217",44,"xo","xo","𗦀","图 39，West 明指碑文咒语末字为 𗦀 的分编码异体。仅演示该处读法。"),
    "18D1E":("n5286",7,"tjị","tjị","𘚈𗊏","韩小忙《西夏文词典》卷八，图 6 标为拟测。仅演示该反切方案，未实现下点。"),
    "18D1F":("n5303",3,"tśia̱²","tśia̱2","𗶃𗓍","《五音切韵》第 23 韵，表 1、2。韩小忙拟 𗶃𗓍 切，与 𗨑 同音，保留不同字头。下划未实现。"),
}
ISSUES = {
    "17252":"疑标","17A1F":"疑标","17DF0":"疑标","17FB0":"疑标","18477":"疑标",
    "173CD":"下点未辨","173E7":"同式分歧","17917":"声母多解","17A7A":"无同式例",
    "17AD8":"ng 对应不明","17ADD":"ê 未核","17B3D":"两体系的同式字交集不足",
    "17B70":"声母多解","17D36":"同式分歧","18031":"声母多解","18166":"介音对应分歧",
    "18382":"ᴛ 不唯一","18403":"lɑɦ 三个音库均未实现目标，不删尾换成 la",
    "18443":"下点及末 n 未辨","184A0":"三体系对照无共同例字","18769":"起首及尾音未核",
    "187ED":"N4724 图 1、2 起音不一致，图 2 编号另有勘误",
    "187EE":"N4724 图 1、2 的起音记号不同，另有字形争议",
    "187EF":"N4724 图 1、2 的元音不同，末 k 实验不能解决该冲突",
    "187F0":"梵语合写，不能指定单音节","187F2":"梵语缩合，不按单字直读","187F3":"梵语缩合，不按单字直读",
    "187F4":"孤例，语境不定音","187F5":"孤例，部件不定音","187F6":"疑为误字","187F7":"原作者明确读音不详",
    "187FA":"经文反切与同音组冲突，不选一读","18D0E":"只有组内位置，字形局部不清",
    "18D15":"切字难辨","18D16":"不同本字形与构拟待核","18D1D":"两处释文识字分歧",
    "18D20":"《同音》56B28，N5314 所拟 rên¹ 的反切上字残损，暂不合成",
}
PAGES = [10,12,14,16,17,18,19,21,23,24,25,26,27,28,29,30,31,33,34,35,36,38,39,40,41,42,43,44]


def evidence(ident, ref):
    if ref.startswith("N5217-"):
        return "n5217", PAGES[int(ref[-2:])-1]
    if ref.startswith("L2012-"):
        return "n4724", 3
    if ref.startswith("UTN42-"):
        return "tn42", [17,19,25,25,35,36,36,37][int(ref[-3:])-4]
    return {"18D1D":("n5286",3),"18D1E":("n5286",7),"18D1F":("n5303",3),"18D20":("n5314",4)}.get(ident, ("",0))


def read(path):
    return json.loads((ROOT/path).read_bytes())


def fingerprint(path):
    return sha256((ROOT/path).read_bytes()).hexdigest()


def main():
    from scripts.phonemes import map_reading
    from scripts.segments import gate, measure, write_json
    for name, (url, expected) in SOURCES.items():
        if fingerprint("private/"+name) != expected:
            raise ValueError("Verify input: "+name)
    merged = {f[0]:f[2] for line in (ROOT/"private/TangutSources-18.txt").read_text("utf8").splitlines()
              if len(f:=line.split("\t"))==3 and f[1]=="kTGT_MergedSrc"}
    mixed = json.loads(gzip.decompress((ROOT/"private/character-info.json.gz").read_bytes()))["entries"]
    base, review = read("data/listening.json"), read("reports/recheck.json")
    pairs = read("data/open-readings.json")["records"]
    ld = read("reports/ld-retest.json")
    if ld["selected"]!="en" or not ld["voices"]["en"]["eligible"]:
        raise ValueError("ld did not qualify")
    ldrow = ld["voices"]["en"]["cases"]["e"]["pair"]["ld"]
    secondary = {r["code"]:[r["system"],r["raw"],int(r["oldid"])] for r in csv.DictReader(
        (ROOT/"reports/secondary-sources.tsv").read_text("utf8").splitlines(),delimiter="\t")}
    records, releases = {}, {}
    old = list(csv.DictReader(io.StringIO(queue()), delimiter="\t"))
    if [r["code"] for r in old]!=review["silent"] or set(merged)!=set(pairs):
        raise ValueError("Inventory mismatch")
    audit = dict(mixed_index_hits=0, unmarked_leads=0)
    for r in old:
        code = r["code"]
        ident, ref = code[2:], merged[code]
        src, page = evidence(ident, ref)
        why = ISSUES.get(ident)
        if not why:
            if src:
                why = "文献只给出语境或疑似异体，不据形借读"
            elif any(pairs[code]):
                why = "仅余调等或问号" if not r["li_fanwen"] else "缺声母或韵母，不能拼合补足"
            else:
                why = "待核字典原条，来源编号不能推出读音"
        entry = mixed.get(r["字"])
        audit["mixed_index_hits"] += bool(entry)
        audit["unmarked_leads"] += any(v and not any(c in v for c in "?-") and
            k not in ("kychanov","sofronov","nishida") for k,v in (entry or {}).get("readings",{}).items())
        record = dict(group=r["下一步"],ref=ref,reason=why)
        if src:
            record["source"] = SOURCES[src+".pdf"][0]+"#page="+str(page)
        records[code]=record
        if ident in SECONDARY:
            name, form, key, note = SECONDARY[ident]
            if secondary[code] != [name,form,review["revisions"][name]] or "?" in form:
                raise ValueError(code)
            rev = review["revisions"][name]
            record["source"] = f"https://en.wiktionary.org/w/index.php?oldid={rev}"
            goal = {"17266":"phi","173CC":"lde","185B2":"lde","17462":"lja","1754A":"tshwew",
                    "18148":"hlə","183F5":"ɕja"}[ident]
        elif ident in BOOKS:
            doc, p, form, normalized, refs, note = BOOKS[ident]
            if (doc,p)!=(src,page):
                raise ValueError(code)
            name, rev = doc, None
            record["anchors"] = {ch:pairs[f"U+{ord(ch):X}"][0] for ch in refs}
            plan = map_reading(normalized,"li")
            key, goal = plan.key, plan.target
        else:
            continue
        record.update(reason=note,reading=[name,form,key,rev])
        if key in releases:
            continue
        if key=="en:ld'e":
            file, ipa = "audio/recovery/"+ldrow["sha256"]+".wav",ldrow["ipa"]
            expected, metrics = ldrow["sha256"], ldrow["metrics"]
        else:
            expected, ipa, *_ = base["clips"][key]
            file = "audio/library/"+expected+".wav"
            metrics = None
        raw = (ROOT/file).read_bytes()
        m = measure(raw)
        if (sha256(raw).hexdigest()!=expected or gate(m) or ipa.replace("ˈ","")!=goal
                or (metrics and m!=metrics)):
            raise ValueError(code)
        releases[key]=dict(file=file,sha256=expected,ipa=ipa,target=goal,metrics=m)
    new = [code for code,r in records.items() if "reading" in r]
    left = [code for code in records if code not in new]
    files = ["scripts/recover.py","docs/recovery-plan.md","data/listening.json","data/open-readings.json",
             "reports/recheck.json","reports/ld-retest.json","reports/secondary-sources.tsv","scripts/gaps.py"]
    write_json(ROOT/"reports/recovery.json",dict(inputs=SOURCES,hashes={k:fingerprint(k) for k in files},
               audit=audit,records=records,releases=releases,new=new,silent=left,playable=len(pairs)-len(left)))
    print(new,len(left),audit)


if __name__=="__main__":
    main()
