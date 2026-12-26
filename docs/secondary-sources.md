# 28 个字头的其他体系转写核对

按上一轮[再检记录](../reports/recheck.json)的 `unmodelled` 集合逐字查固定来源。**28 字、31 条转写**与原输入逐码位一致。索弗罗诺夫 15 条，西田 10 条，克恰诺夫 6 条。5 字的唯一一条记录自带问号，其余 23 字也须另审音段。这里只核对公开转录、同式例和记号，未据原书图版重新校录。比对用过的同字两栏不构成新盲测证据。

## 可复算的核对办法

- 从 [mkpoli 固定汇编](https://github.com/mkpoli/tangut-input/blob/0d10b6020a7020000a53ee22b55c7eda646755f8/data/wiktionary/txg-readings.json.gz)原样取得 `private/txg-readings.json.gz`，在仓库根运行 `python scripts/secondary_sources.py`。只用标准库。校验 SHA-256 和修订号，保留原串。原输入为英语 Wiktionary 贡献者的[西田](https://en.wiktionary.org/w/index.php?oldid=79050798)、[克恰诺夫](https://en.wiktionary.org/w/index.php?oldid=79050795)、[索弗罗诺夫](https://en.wiktionary.org/w/index.php?oldid=79050799)、[李范文](https://en.wiktionary.org/w/index.php?oldid=79050796)和[三宅](https://en.wiktionary.org/w/index.php?oldid=79050797)表。按字头筛选、分组、统计，衍生表依 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 发布。
- [逐字核对表](../reports/secondary-sources.tsv)先找同体系完全同串的其他字头，另做一次只忽略末位单个 1 或 2 的比较，保留韵母、附标、介音和疑标。31 条中只有 6 条可找到完全同串的其他字头，放宽后有 21 条。NFC 检查没有再增加例字。下文的「同式」指第二种比较，末数仅用于分组，不补声调。问号相同也不算读音相同。
- [指纹、前缀分布和交集](../reports/secondary-sources.json)列出部分争议记号在原表中所有以该串开头的字头，对照三宅栏首个 a、e、i、o、u、y 前的字符串，去除末尾一个 w。此为拼写统计，不是自动判定声母。空项记 ∅。不把同式字的李、三宅读音回填到待核字。

## 可供实验的文字依据

| 字头 | 原串 | 按字头复核与限制 |
| --- | --- | --- |
| U+17266 𗉦 | 索 phi | 同式 10 字，三宅均 phi4，李均有 j。按索栏可测试 ph+i，h 是送气近似，不能自行补 j。 |
| U+173CC 𗏌、U+185B2 𘖲 | 索 lde | 两字同串。其余有李读法的 7 字中 5 个 le、2 个 lew。索体系区分 ld 和 l，直接试读须保留 ld，不据多数改写。 |
| U+17462 𗑢 | 索 li̭a | 同式 10 字李栏均写 lja 骨架，2 例又带下线。i̭ 可用滑音 j 测试，不能把下线当成这一字的已知特征。 |
| U+1754A 𗕊 | 索 tshweɯ | 4 个同式字李、三宅均见 tshwew 骨架。可比较 -eɯ 与 -ew，若用 w 必须标记替代，不能认定二者等值。 |
| U+18148 𘅈 | 索 lhə1 | 5 个同式字李栏均有 lhə 骨架，其中 1 个带下线。可用 hl 做已有工程代理，未证实为清边音或边擦音。 |
| U+183F5 𘏵 | 克 śi̯a2 | 5 个完全同串字，放宽至 15 字时李栏皆有 śja 骨架，其中 1 个带下线。若试读 ś+j+a，只署克栏，目标字李栏的 -ja2 仍缺起音。 |
| U+18403 𘐃 | 西 lɑɦ | 8 个同式字李、三宅均有 la 骨架。若只听 la，必须标明 ɑ 及 ɦ 没有按原串实现，不能以此否定尾部区别。 |

这些是实验候选，不是放行清单。龚煌城对[《同音》第九类声母](https://www1.ihp.sinica.edu.tw/Publications/Bulletin/177/Article/605)的研究及其[英文提要](https://www11.ihp.sinica.edu.tw/storage/w2_file/3574diBPPgj.pdf#page=20)列出索氏 l、ld、lh 等类别，且讨论了不同解释。三宅分别讨论过[索氏介音 i̭](https://amritas.com/090117.htm)、[第 44 韵的多家写法](https://amritas.com/110108.htm)、[尾音可能的替代解释](https://www.amritas.com/150207.htm)、[lh 的读法问题](https://www.amritas.com/120825.htm)和[西田的 -ɦ](https://www.amritas.com/120929.htm)。这些资料帮助判断替代时可能丢失哪些对立，不能证明某字的实际历史发音。

## 不可机械转换的反例

- **疑标**。U+17252 西 ši?、U+17A1F 克 ndźa?、U+17DF0 克 ndu?2、U+17FB0 西 lo(?)、U+18477 克 ?i̯ạ2。最后一项虽有另一个带相同问号的例字，也不能借其声母补缺。
- **声母多解**。U+18382 西 ᴛu 仅两个同式例，李、三宅均为 thu 骨架。但西田 ᴛ 起首的 67 字，三宅对应 n 19、t 18、d 15、th 14、缺 1。不能据两例把 ᴛ 统一解释为 th。U+17917、U+17B70、U+18031 的索 z̀ 在全表对应三宅 z、zh、l、lh 等，对照三宅[第九类声母比较表](https://www.amritas.com/130928.htm)。U+17AD8 的索 ngɪ̭ə̣ 仅三例同式字，皆对应李 gjwɨr 骨架，不能见 ng 就读 ŋ。
- **附标与尾部**。U+173CD 西 tshị 无同式例，西田下点需要独立解释。U+173E7 索 ꞏụ 五例同式字中李为 ɣur 的有三例、ꞏụ 两例。U+17ADD 索 ldwê 无同式例，不能把 ê 直接按 e 处理。U+18166 索 nɪ̭e 在三宅栏有四种不同对应。U+18443 索 lhi̭ọn 两例同式字李均为 lhjọ2，不能据此默删末 n 或推断其与下点的关系。
- **不能沿用邻字尾音**。U+17A7A、U+17D36、U+18769 分别为西 ʁʷɪɦ、lɔɦ、ⁿdžʷɪɦ。同式例为 0、13、1 个。中间 13 例的李栏涉及 lo、low、lwo、lọ，不能把 U+18403 的简化办法推广给它们。
- **同字多体系**。U+17B3D 𗬽 的克 ri̯ẹ 有 56 个同式字，西 rǐẽ 有 4 个，同式集合交集仅 U+17B40 𗭀。该字李 rjɨj2、三宅 len4，不能据此判为同一读法或异体。U+184A0 𘒠 的克 źi̯uo1、西 ʟǐʷo1、索 z̀i̭uo1 三套同式集合交集为空。三种起音不可合并成一条确定读音。
