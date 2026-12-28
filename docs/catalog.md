# 全库导入与逐条审查

## 复算

用 Python 3.12 运行 `python scripts/catalog.py --fetch`。仅下载缺少的固定输入，核对 [清单](../reports/catalog.json) 中三个文件的 SHA-256。输入已在本地时执行 `python scripts/catalog.py`。后续用 `python -m unittest discover -s tests -p test_catalog.py -v` 检查全库。20 字试听单列在 test_data.py。所有分母均为当前固定版本，更新时应单列新版本并保留旧结果。

## 对齐原则

1. 以 [inventory.txt](../data/inventory.txt) 全部 6,177 个码位为键。用字形本身计算码位与来源声明对照。拆分状态、字典号和相同读音均不作为删重依据。
2. `private/catalog.json` 的 inputs 列出版本链接、指纹与使用限制。records 的每个元素代表一个字头，entries 保存原合编行下标及李范文、龚煌城、三宅三栏的原串和状态，wiki_pair 是独立读取的开放两栏。entries 为空表示该表无行，行内空串与带问号的存疑原串分开处理。未确认历史调值一律为 null。
3. 李、龚栏明确末数 1、2 按调类读取。三宅栏的 `final_digit` 只保存整理串末数，不推算声调。经[原模块复核](primary-followup.md)，93 项保留 `<sub>?</sub>`，末数来自原上标，等别一律留空。其余 5,967 项的末数 1–4 来自明确下标，按韵等索引记录，参照[三宅本人对照表的转写和韵类列](https://www.amritas.com/Tangut/tangutdb-1-0.pdf#page=13)。其中 U+17F76、U+183F5、U+18477 的音段有问号，分别保留一、三、四等信息，读音仍标为存疑。
4. rhyme_candidates 保留韵书所有同形行、序号、原码位、正字参照、字典编号列、韵号、调类原串和反切注。只有字码相符的 exact 行才参加比较。缺码与码位不符的行均隔离，不改写。字典编号顺序见 id_columns。多行候选与异读不是一一对应，不能把每一行都视为新读音。
5. `private/differences.json` 逐条列出序号、字形码位、表中码位和原因。[公开审查表](../reports/catalog-review.tsv) 排除龚栏逐项判定。[公开拟音表](../data/open-readings.json) 只投影允许再分发的两个 Wiktionary 栏，顺序见 order，按码位寻址。源表没有条目时用 null。未将龚栏批量结果和完整韵书附入网页。

## 结果与限制

- 合编表有 6,144 行。其李、三宅栏逐字与同一整理项目的 Wiktionary 版本对照，相交部分一致。开放表另有补区 9 字的李栏。二者同源，不构成独立旁证。
- 开放两栏分别有 6,001、6,060 个非空项。合计 6,069 个不同字头有至少一项，108 个两栏均空。三宅有 96 项标疑，非空不代表可读。受限的龚煌城栏合编原串有 5,827 项未见疑号，42 项标疑，275 项空白。
- 韵书 6,112 行，27 行未填码位、3 行字码冲突。相符 6,082 行，涉及 6,074 字。35 个字形有多个候选行，其中 8 个有多个字码相符的候选。103 个字头没有字码相符的行。多行候选均保留。
- 在可比行内，李、龚的明确调类末数各有 49、48 次与韵书调类不同。每一条是原拟音行与韵书行的配对，可能涉及多读或错配。不能据次数比较两系统的历史准确度。汇总中的不同问题可重叠。

## 署名

[英语 Wiktionary 贡献者](https://en.wiktionary.org/wiki/Module:txg/data)，[李范文栏修订 79050796](https://en.wiktionary.org/w/index.php?oldid=79050796) 和[三宅栏修订 79050797](https://en.wiktionary.org/w/index.php?oldid=79050797)，经 [mkpoli 整理](https://github.com/mkpoli/tangut-input/blob/0d10b6020a7020000a53ee22b55c7eda646755f8/data/README.md)，本项目选两栏、按字头重排并明确缺失状态。两栏及其改编按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 发布。其余来源和限制见 [SOURCES](../SOURCES.md)。
