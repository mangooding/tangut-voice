"""Verify the 15 fourth-round locators, including collisions; never infer readings.

The visual observations below are transcriptions of this review. The script
checks their exact sources and tabulates them; it does not perform OCR.
"""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "private"
REPORTS = ROOT / "reports"
WEST = "https://www.babelstone.co.uk/Tangut/"
SOURCE = {"ty.js": WEST+"TongyinLookup.js", "wh.js": WEST+"WenhaiLookup.js",
          "110827.htm":"http://amritas.com/110827.htm",
          "110910.htm":"http://amritas.com/110910.htm",
          "n4722.pdf":"https://unicode.org/L2/L2016/16111-n4722-tangut-var-seq.pdf"}
CHECKSUMS = {
    "110827.htm": "1e139effaef36b409f0966427822d056f76fcfac08405dff5143b1b0fe89a942",
    "110910.htm": "b03520d71807cbc6a724c54cff0eb19c0331e2b54d1f76f48947eadc42bef225",
    "n4722.pdf": "e6d80614aac19cb4ae3d510b0797f83166f278d47425db201fef5fdc66334a2d",
    "Tongyin_A_12B.jpg": "0d239eccc47b9ba64163d871d2c295b6913334bef92654cfe1f8e44980009d02",
    "Tongyin_A_19A.jpg": "bce4ad17962f354763cdf69b1c4008aeed5dd1ba4aca02b3ace2cb78a295d77b",
    "Tongyin_A_34B.jpg": "e530729db68c4b61f9471873278c95cf012d2bb60c3297099dda20f7932e7b28",
    "Tongyin_A_37B.jpg": "bf5dd8b24009f5150ad6a819f89066a271d674abe7409afd94dbe5ce892284c1",
    "Tongyin_A_39A.jpg": "06ddd8785b60842a657173a144b3ab250637f7c80f1445445eb03d4cadfc42d8",
    "Tongyin_A_41A.jpg": "939fda81512345f8c1e7bc6b5f5d9137fa5d7c99f8da2c251b07945ead0c3a77",
    "Tongyin_A_45A.jpg": "bf0e0e122a63d4af41f42c50a51c99ff192467cdffa57c16c2be800afd9a02b4",
    "Tongyin_A_54B.jpg": "bf5dc9e97717c573c3e559dd9d1e2b3b4efc8f74353e64b37ce683a79d8d2a48",
    "Tongyin_B_19B.jpg": "ffb9ea3a1304c9a52e149f768890e5b57277fe26ca892d1f451d6477f82567c1",
    "Tongyin_B_20B.jpg": "35deb3928ae63e696c5081cbb3a72d990aa9488c61821f2fd262739783dbca8e",
    "Tongyin_B_35A.jpg": "1595d1a66e8c8a64f16aad33ea7f5f2b5441193fcb52908676eedbb4072212ee",
    "Tongyin_B_38A.jpg": "db4c4f73d31d0d82e5b456bc1702252656e7808b8c35bd334a0e129c58cf9a2a",
    "Tongyin_B_39A.jpg": "a449abccf951d59ac3463e410c0a5f60541b641f05ae57d403175728dca9c79d",
    "Tongyin_B_41B.jpg": "050b865248ff54af5963e961aa0a1b31d1382af7cb052f70021a69547a33126d",
    "Tongyin_B_45B.jpg": "3dc08e6dbb94825173ff5ab59458e734ed9a9bcd23ec8a9ced5b466c11f7cb2d",
    "Tongyin_E_56B.jpg": "1bb78132f1f15b983fd120f3de0f796d973bf1c9319fce968b46fd6e5e21c60e",
    "ty.js": "91c8b9b2b55ee801ac201975fdff0d626dbe0de9624d6b88dc083ab87dd631b0",
    "Wenhai_M07B.jpg": "2e061c0e9b0b5c4179d651ac72be0373ace2f50ab78cd91d3b61756b3ca49bb1",
    "Wenhai_M11B.jpg": "bbf6e6b5c1d7774791d0b9c9b168ed8b8d447fefe5b0004447e57c10b6160afe",
    "wh.js": "678aebcca824de478ff624f6b71c957ac4d2bedeb92e12b7348a87239eacfae0",
}
RHYME = "25f47f08ea77948503472c03b0155ca1b7e5d7c54f3da011d93cfc5a64107f95"

# L2008 key in West's index, manual comparison of A / B (or B / WH).
NOTES = {
    "𗃐": (1885, "乙本第六栏第五格见简形，前接 𗆭，格末圈隔。West 同格另索引 𗾆。三宅的拟读仅及腰义。",
          "杂卷第七叶背面第四栏第二大字更似 𗾆。West 同位列两字，不能直接转用切语。"),
    "𗆅": (1911, "第一栏第七格可辨左侧竖笔和右部。与 𗡇 相邻，次序需与乙本分开。",
          "第七栏第七格可辨，前后为 𗡖、𗡇。三字开放栏均缺完整音段。"),
    "𗇥": (1159, "第六栏第六格可辨上横及下方两部。另查韩小忙图表列出两版字位。",
          "第六栏第二格可辨，与甲本对应。《文海》杂卷的补充线索有异字分歧。"),
    "𗈎": (1187, "第三栏第五格可辨，上格为 𗦍，圈界可见，二字均缺完整拟音。",
          "第一栏第四格墨重。前后排列与甲本有别，不据相邻字借读。"),
    "𗋴": (3548, "第五栏首格墨浅，整体构形可比对乙本，细笔待核。",
          "第四栏第六格左右构形可比对。仅由字位不能确定调类。"),
    "𗌓": (2729, "第六栏首格可辨。另见《文海》用作切上字，不能由此推回本字韵调。",
          "第三栏第二格与甲本对应。用作切上字只能提供起音线索。"),
    "𗌕": (3007, "第二栏第四格可辨。Li 2008 的 3007A 与检索脚本整数键分列。",
          "第四栏首格可辨。原栏起音缺文，字形定位不能补足声母。"),
    "𗌤": (3034, "第三栏第七格可辨。补查英藏残叶 56B，第三栏未见可核图像。"),
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def source(name):
    if name in SOURCE:
        return SOURCE[name]
    if name.startswith("Tongyin_"):
        return WEST+"Tongyin"+name.split("_")[1]+"/"+name
    if name.startswith("Wenhai_"):
        return WEST+"Wenhai/"+name
    raise ValueError(name)


def verify(name, fetch):
    dest = LOCAL/("loci-"+name)
    if not dest.exists() and fetch:
        req = Request(source(name),headers={"User-Agent":"TangutVoiceResearch/0.1 (https://github.com/mangooding/tangut-voice)"})
        with urlopen(req, timeout=45) as resp:
            raw = resp.read()
        require(sha256(raw).hexdigest()==CHECKSUMS[name], "Edition changed: "+name)
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes(raw)
    raw = dest.read_bytes()
    require(sha256(raw).hexdigest()==CHECKSUMS[name], name)
    return raw


def tables(fetch):
    files = {name:verify(name,fetch) for name in CHECKSUMS}
    tables = []
    for name in ("ty.js","wh.js"):
        data = files[name].decode("utf8")
        keys = re.findall(r'L2008\[(\d+)\]\s*=\s*(\[[^\n;]+\])\s*;',data)
        tables.append({int(i):json.loads(s) for i,s in keys})
    require(b'38A65' in files["110827.htm"] and b'1885 for 3087' in files["110910.htm"],"Miyake text")
    ty, wh = tables
    require(ty[1885][2]=="38A65a" and ty[3087][2]=="38A65b" and ty[2356][2]=="38A64a","TY collision")
    require(wh[1885][1]==wh[3087][1]=="M07.242" and wh[2356][1]=="M07.241","WH collision")
    require(wh[779][1]=="M11.211" and not wh[1159][1],"L1159 disagreement")
    require(not ty[3034][2],"L3034 new reference")
    return tables


def render(fetch=False):
    ty,wh = tables(fetch)
    pages = json.loads((REPORTS/"primary-followup.json").read_bytes())["pages"]
    tsv = io.StringIO()
    writer = csv.writer(tsv,delimiter="\t",lineterminator="\n")
    writer.writerow("code char source locator status note url oldid index_id plate sha256".split())
    raw=(ROOT/"synthesis/rhyme.csv").read_bytes()
    require(sha256(raw).hexdigest()==RHYME,"rhyme.csv")
    records=list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))[1:]
    checked=set()
    for code, refs in sorted(pages.items()):
        ref=refs["en"]
        locs=ref["locators"]
        if not locs:
            continue
        char=chr(int(code[2:],16))
        lfw,*notes=NOTES[char]
        require(len(notes)==len(locs),code)
        for (key,loc),note in zip(sorted(locs.items()),notes):
            is_wh=key=="wh"
            tab=wh if is_wh else ty
            col=2 if key=="tyb" else 1
            require(code=="U+1"+tab[lfw][0] and tab[lfw][col]==loc+("" if is_wh else "a"),code)
            table_ref="Z.07.242" if is_wh else loc
            pos={"tya":16,"tyb":12,"wh":21}[key]
            hits=[r[1] for r in records if r[pos]==table_ref]
            require(hits==["𗾆" if char=="𗃐" else char],(code,hits))
            plate="Wenhai_M07B.jpg" if is_wh else f"Tongyin_{key[2].upper()}_{loc[:3]}.jpg"
            require(plate in CHECKSUMS,plate)
            link=WEST+("Wenhai" if is_wh else "Tongyin")+"Lookup.html?lfw="+str(lfw)
            state=("异字待决" if is_wh else "同格异索" if char=="𗃐" else
                   "轮廓相符" if loc in ("34B51","20B14") else "字位相符")
            writer.writerow([code,char,key,loc,state,note,link,ref["revision"],lfw,
                             source(plate),CHECKSUMS[plate]])
            checked.add((char,key))
    require(len(checked)==15 and {k for k,_ in checked}==set(NOTES),"incomplete review")
    require([r[1] for r in records if r[12]=="56B33"]==["𗌤"],"56B33")
    require([r[1] for r in records if r[21]=="Z.11.211"]==["𘄯"],"M11.211")
    require(any(r[27]=="𗌓" for r in records),"upper speller")
    return tsv.getvalue().encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--fetch",action="store_true",help="Download missing public references into private/")
    args=parser.parse_args()
    out=render(args.fetch)
    (REPORTS/"loci.tsv").write_bytes(out)
    print("8 heads, 15 locators. Consult docs/loci.md for manual readings and ambiguities.")
