# 𘟰、𘟲、𘟳 的合写与分写

三字都保留缺音状态。𘟰、𘟲 各有一组可核实的分写字序，可用项目已有单字音逐字对照。𘟳 只有一例，构字解释有争议，暂不指定展开序列。没有从梵文拼读倒推西夏语，也没有把合写视为一个确定的音节。

## 合写见在哪里，分写见在哪里

| 字头 | 合写位置 | 分写证据与限度 |
| --- | --- | --- |
| 𘟰 U+187F0 | 圣彼得堡东方文献研究所 Tang. 293，藏号 1149，旧号 4900。末页题名中用这个字转写 *vajra*。[N4724 第 4–5 页图 3、4](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf#page=4) | 居庸关云台东壁第 10 栏见 𘄍𗱽𘃜 一次。[UTN 42 第 17 页图 8](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=17)引用相同的碑文材料。两份报告不能算两次独立见证。分写并非从 Tang. 293 同卷抄出。 |
| 𘟲 U+187F2 | 《喜金刚现证如意宝》第 223 栏两见，有一处前接 𗙕。[UTN 42 第 26 页图 17](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=26) | [第 25 页](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=25)列 𗙕𗍣𗱽𘃜 与 𗙕𘟲 的尊名转写对照。𗙕 属前接部分，不计入合写字。李若愚的拆解见[第 30 页图 21](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=30)。居庸关东壁第 17–21 栏另见 𗍣𗱽𘃜，作者计四次，见[第 34 页图 28](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=34)。 |
| 𘟳 U+187F3 | 同一卷第 144 栏 𗙕𘟳，仅一例。[UTN 42 第 28 页图 19](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=28) | 语境可定位对应词，但字形缺少前两例表示 *va-* 的部分。作者认为或为 𘟲 的抄误，另有刻意缩写的可能。见 [N4896 第 2 页](https://www.unicode.org/wg2/docs/n4896-TangutAdditionsCorrections.pdf#page=2)和 [UTN 42 第 25–26 页](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=25)。不补首字，也不把余下部分单独读成两个音节。 |

以上核查依据是 West 与 Zaytsev 的《Unicode 技术说明》第 42 号第 2 版（2019-12-21），及所列提案中的转录和图版说明。未接触原卷或原碑。碑文例次均来自同一处碑刻，卷内重复也不能充当新的独立盲测。

## 能比较什么

| 分写位置 | 字头 | 李范文栏 | 三宅栏 |
| --- | --- | --- | --- |
| 第一组首字 | 𘄍 U+1810D | ba2 | ba1 |
| 第二组首字 | 𗍣 U+17363 | bja2 | ba4 |
| 两组第二字 | 𗱽 U+17C7D | dzjɨ1 | dzy4 |
| 两组末字 | 𘃜 U+180DC | rjar1 | rar4 |

两组首字在李栏有无 j 的差别，在三宅栏仅有末数之别。三宅末数是等别标记，当前未展开，因此两组在三宅简读下**三条波形都相同**。这项反例说明，单凭当前试听不能认定两种分写同音。前两种文献中的转写、表内的开放拟音、工具发出的近似音须分别理解。单字依次播放时，语音库也随音段改变，不能据此推断合写时的音节数、连读或真实韵律。

## 复核

源 PDF 的网址与 SHA-256 见[输入记录](../reports/recovery.json)的 `n4724.pdf`、`tn42.pdf`。以 PDF 页码为准。字序采用作者给出的原字，按码位检查[开放两栏](../data/open-readings.json)与[音频索引](../data/listening.json)。两栏的修订、署名与 CC BY-SA 4.0 条款见[来源说明](../SOURCES.md)。在项目根目录用 Python 运行下列检查。

```python
import hashlib, json
from pathlib import Path

read = lambda name: json.loads(Path(name).read_bytes())
forms = read("data/open-readings.json")["records"]
audio = read("data/listening.json")
for head in "𘟰𘟲𘟳":
    k = f"U+{ord(head):X}"
    assert k in read("reports/recovery.json")["silent"]
paths = []
for sequence in ("𘄍𗱽𘃜", "𗍣𗱽𘃜"):
    row = []
    for ch in sequence:
        code = f"U+{ord(ch):X}"
        hashes = [audio["clips"][key][0] for key, _ in audio["routes"][code]]
        for h in hashes:
            raw = (Path("audio/library") / (h + ".wav")).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == h
        print(ch, code, forms[code], hashes)
        row.append(hashes)
    paths.append(row)
assert paths[0][0][0] != paths[1][0][0]
assert [r[1] for r in paths[0]] == [r[1] for r in paths[1]]
```
