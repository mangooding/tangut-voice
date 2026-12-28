# 𘟭、𘟮、𘟯 的两处 2012 年印本

**可以按印本比较，不能据此选定一个历史读法。** 三字在现有李范文、三宅两栏均为空。这里另记论文和字典补遗，保留字典误号与两处记音的差别。两处都没有给这些音串附上明确的调类。任何统一音高演示均不补声调。

## 原件与比对单位

- A 为李范文 2012 年俄文论文，刊于《Тангуты в Центральной Азии》第 206–212 页。[俄科学院东方文献研究所原篇第 9 个 PDF 页](https://www.orientalstudies.ru/rus/images/pdf/b_popova_ed_2012_14_li.pdf#page=9)的印刷页码是 212，三条均在同一表内。另据 [N4724 第 2 页图 1](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf#page=2)和 [UTN 42 第 11 页图 1](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=11)核字。原论文表中字头旁的两行小号数字不作调号。
- B 为李范文《簡明夏漢字典》2012 年版第 722 页补遗，ISBN 978-7-5161-1544-2。依据 [N4724 第 3 页图 2](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf#page=3)和 [UTN 42 第 12 页图 2](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=12)的原页影印，未另见纸本。后者注明该书此页的印刷网点影响辨认。人工按字形、音类、释义和例句核对，标记模糊处不依自动识别纠正。
- 两份编码文献都转引 A、B，不能视为四份读音证据。材料指向同一俄藏《孝经》西夏文草书写本 Tang. 1，登记号 1，旧号 2627。见 [UTN 42 第 13–15 页图 3–6](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=13)。这些材料均已见，不能计入独立盲测。

## 逐字核对

| 码位与字头 | A 论文印刷页 212 | B 补遗印刷页 722 | 比较边界 |
| --- | --- | --- | --- |
| U+187ED 𘟭 | 6075，牙音 ŋa | 印作 6074，喉音 ya | 《开宗明义章》所引《大雅》的「雅」。B 的编号按图 2 旁注勘为 6075。起首音类与拉丁字形都变了。B 的首符形似 y，缺少同书凡例支持，不擅自解释为 j 或 ɣ。 |
| U+187EE 𘟮 | 6076，正齒音 zja | 6076，正齒音，暂录 źja | 《诸侯章》「社稷」的「社」。B 的 z 形附近可见附标，原图不够清晰，ź 为工作转写。两处同列正齒音，不能由此推断作者意在区别两个声母。 |
| U+187EF 𘟯 | 6077，齒頭音 tsjwak | 6077，齿头音 tsjwək | 同句的「稷」。两处均见末 k，差异在 w 与 k 间的元音。可按 a 与 ə 设计成对演示。检出末 k 不解决元音分歧。 |

三字与编号的关系另对 [Unicode 18 TangutSources](https://www.unicode.org/Public/18.0.0/ucd/TangutSources.txt) 中的 L2012-6075 至 L2012-6077 核实。[UAX 60 对 L2012 的定义](https://www.unicode.org/reports/tr60/)用于定位字书。West 与 Zaytsev 在 UTN 42 第 11 页对字形取舍有单独说明，6076 倾向论文的中间构件，6077 倾向补遗的写法。字形取舍不能代替记音判断。「雅」「社稷」说明转写对象，不能由现代汉语读音反推。

## 可复算的标记检查

在项目根运行下列标准库代码。它只检验当前[开放李栏](../data/open-readings.json)里的记号分布，不能替代对 2012 年印本的判读。该栏共 6,001 个非空字头。y 和 j 起首各 0 字，ɣ 起首 160 字，ŋ 起首 120 字，zj 和 źj 起首分别有 58、49 字。样本中不存在以 y 开头的现成对应，不能按某个其他体系的字母表擅配。zj 和 źj 在此表可分，仍须给 B 的附标辨读留出不确定性。

```python
import json
from pathlib import Path

rows = json.loads(Path("data/open-readings.json").read_bytes())["records"]
assert all(rows[f"U+{n:X}"] == [None, None] for n in range(0x187ED, 0x187F0))
li = [v[0] for v in rows.values() if v[0]]
print(len(li), {s: sum(v.startswith(s) for v in li) for s in ("y", "j", "ɣ", "ŋ", "zj", "źj")})
```

## 演示的边界与指纹

按 [项目转写](../scripts/phonemes.py)中已有的约定，A 的 ŋa 可对照 `es:N'a`。A 的 zja 与 B 暂录的 źja 若作记号对比，可分别测试 `es:zj'a` 和 `es:Z;j'a`，后者把 ź 近似为 ʑ。两种末 k 的试验目标可分别写成 `es:tsjw'ak` 和 `es:tsjw'@k`，不推广到整库。上述是待验的控制码，只有音段与工程质量另行通过才能供听。若对版本或音值作出新判读，应保留旧案及来源。

2026-12-28 核对，Poppler 渲染图 1、2 和论文原页。复核可下载上述公开 PDF，按页码查看影印，使用 SHA-256 对照原文件。

| 输入 | SHA-256 |
| --- | --- |
| 俄科学院原篇 | `ab8fc4428f82e1eb29d8a44fc93ea52c3e10138330626552b171069783ca1c88` |
| N4724 | `4c5a7f3eab9e8032432b0a1a61f71c05395a9d2c0444ee221dce429f1ed737b9` |
| UTN 42 第 2 版 | `da5b91b0f1963e131bc1743e07ae87405a2083c5d493babb834bea6013e78539` |
| 开放转录 | `319512baf8824a44a33bd6808cd308cf980d5621efe1c0e0d9bcd7cb68daa72f` |

[逐条校读表](../reports/editions.tsv)只引这三字的局部记载。西夏字统一按 Unicode 码位展示，未重制书中图版。
