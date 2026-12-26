# 扩库转写核对

2026-12-27。输入为 [开放两栏](../data/open-readings.json)，来源、修订号和 CC BY-SA 4.0 署名见 [数据说明](catalog.md)。下文把转写符号、可能表达的音系特征和合成替代分开。没有逐字校对李范文纸本或三宅 2019 数据库原表。

## 字母和末数

- 三宅的[数据库说明](https://www.amritas.com/150207.htm)分别记录声调和韵等。开放表末位 1 至 4 按等别索引，不能用来选高降或中平。例见 [𗄅 的词条](https://en.wiktionary.org/wiki/𗄅)，三宅转写的前置上标 2 和后置下标 3 属不同字段。该表简写为 `chwo3`，不含前置调类。该说明也把元音起首、`w` 起首和 `v` 声母分开，`lh` 的实现有多种解释。
- 三宅在[2019 年的讨论](https://www.amritas.com/191109.htm)以 `q` 标紧张特征，`y` 指不带明确前后圆唇色彩的元音。转用 [ɨ] 等只是一种提示。作者[讨论撇号韵](https://www.amritas.com/141101.htm)时明确保留音值未定。不能把韵部 `q` 直接读作小舌塞音，也不能将撇号一概读作喉塞或自动加长。
- 三宅的[简写讨论](https://amritas.com/121229.htm)区分鼻化、卷舌和普通元音。韵部 `n`、`r` 在本项目中可分别作为鼻化、卷舌的提示。若用鼻辅音、近音代读，应记为替代；不能因此确定有独立辅音韵尾。不要把声母 `n`、`ng`、`r` 算作这些标记。
- 李栏 1、2 对应调类，不提供绝对频率。下点、下线、鼻化波浪线分别保存，不能整体剥除附标后就称等值。下点与紧张、鼻化线与鼻化、元音后的 `r` 与卷舌有关的解释可参考[三宅对常见写法的说明](https://www.amritas.com/110917.htm)，原栏逐项解释仍待查本。龚勋 [GX202411 说明](https://github.com/semakosa/tangut-pronunciation-db/blob/main/docs/GX202411-zh.md)中下线的用法不能直接移植到李栏。李栏 `ꞏ` 有 264 个字头，本次仅识别为起首标记，具体喉部实现未独立核实。

## 用同字两栏检验一一对应假定

每字头在每行最多计一次。筛掉三宅缺项和含问号项，三宅侧只检索首个元音以后的符号。不同标记允许重叠。下列反例否定无条件替换；也可能涉及两栏选读不同，不能据此判哪种历史读音正确。

| 李栏标记 | 有标记字头 | 三宅可比较 | 韵部有对应符号 | 不吻合例（李、三宅） |
|---|---:|---:|---:|---|
| U+0323 下点 | 981 | 978 | q 966 | ꞏjịj2、e4 |
| U+0331 下线 | 748 | 746 | 撇号 738 | lja̱2、rir4 |
| U+0303 鼻化 | 176 | 175 | n 174 | khã1、jiq3 |

复算时从仓库根目录运行以下 Python 代码。原串保持不变，NFD 仅用于计数。

```python
import json, unicodedata
from pathlib import Path
rows = json.loads(Path("data/open-readings.json").read_bytes())["records"]
for mark, target in [(0x323,"q"), (0x331,"'"), (0x303,"n")]:
    marked = [(x, y) for x, y in rows.values()
              if x and chr(mark) in unicodedata.normalize("NFD", x)]
    valid = [(x, y) for x, y in marked if y and "?" not in y]
    matches = 0
    for x, y in valid:
        i = next((i for i, ch in enumerate(y) if ch in "aeiouy"), len(y))
        matches += target in y[i:]
    print(hex(mark), len(marked), len(valid), matches)
```

## 不能静默归并的记号

李栏 11 项含连字符，位置有异，不能猜补残缺音节。U+17EE6 的 `zẽ(lẽ)2` 保留括号原串，不能自动删除其中一读。U+182E2 的 `ńia1` 含带重音的声母，不能丢掉重音后自动等同 `nia1`。三宅 96 项含问号，包含带 HTML 下标的原串；即使末数恰为 1 至 4，也不能补全存疑音段。
