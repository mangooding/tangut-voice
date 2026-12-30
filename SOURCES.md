# 版本和来源

## 第三轮补音与声学实验

- 字典定位据 [Unicode 18 TangutSources](https://www.unicode.org/Public/18.0.0/ucd/TangutSources.txt)，© 2026 Unicode, Inc.，沿用 [Unicode License v3](assets/UNICODE-LICENSE.txt)。引用研究者给出的反切、拟音及字头分析，非 Unicode 对音值的认定。[逐字页码、作者与取舍](docs/recovery.md)对应 [N4724](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf)、[UTN 42](https://www.unicode.org/notes/tn42/)、[N5217R](https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf)、[N5286](https://www.unicode.org/wg2/docs/n5286_TwoTangutIdeographs.pdf)、[N5303](https://www.unicode.org/wg2/docs/n5303-additionalTangut.pdf) 和 [N5314](https://www.unicode.org/L2/L2025/25165-wg2-n5314.pdf)。未分发影印件。
- [补音记录](reports/recovery.json)保留来源与指纹。外部混合索引只核查，未再发布。[三体系核对表](reports/secondary-sources.tsv)及本次新增的开放转录衍生编排与合成波形（audio/recovery、audio/nasal、audio/tense）按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享，署名沿用下列开放来源与 Tangut Voice，个别文献引证仍归原作者。调谱及收尾处理见[紧张标记](docs/tense.md)，起音的选择、反向和时序检验见[ŋ/g](docs/nasal.md)。

## 单字扩库

英语 Wiktionary 贡献者的 Module:txg/data，由 mkpoli 汇编为[固定输入](https://github.com/mkpoli/tangut-input/blob/0d10b6020a7020000a53ee22b55c7eda646755f8/data/wiktionary/txg-readings.json.gz)。原修订内容见[李范文](https://en.wiktionary.org/w/index.php?oldid=79050796)、[三宅](https://en.wiktionary.org/w/index.php?oldid=79050797)、[西田](https://en.wiktionary.org/w/index.php?oldid=79050798)、[克恰诺夫](https://en.wiktionary.org/w/index.php?oldid=79050795)和[索弗罗诺夫](https://en.wiktionary.org/w/index.php?oldid=79050799)。后面三表只用于二栏无可用样音的字头，修订号、SHA-256 与所取原串见[再检记录](reports/recheck.json)。

Tangut Voice 按码位对齐、筛选和注记，另用 eSpeak NG 及 Praat 合成统一音高样音。[扩库索引](data/listening.json)、[待核表](reports/silent.tsv)、扩库与再检记录中的衍生数据及 [audio/library](audio/library) 新制样音按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 署名并以相同方式共享。没有使用批量龚煌城栏合成。探针音节和替代规则见[实验记录](docs/expansion.md)，工具版本见[依赖](synthesis/requirements.txt)。本项不改变原二十字及试诵的权利范围。

## 首批材料

选用既有《西夏听字》二十字离线试听包的顺序、三栏、韵调、释义提示、合成 WAV 与生成脚本。独立重排，补加汉藏文献定位、异读与核验状态。未收入影印件。以下原始材料各按其自身许可使用。

- 万彬《西夏文造字谱》[五订稿](https://github.com/mangooding/tangut-atlas/tree/6c47b9902e7c345372aa11fd427be1b82140d491)和[十九订稿附表](https://github.com/mangooding/tangut-atlas/tree/3c71b5020a42d712e45be0f770949ae13aecdc03/data)。研究编排依据 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名并标示改编。详见[原说明](https://github.com/mangooding/tangut-atlas/blob/3c71b5020a42d712e45be0f770949ae13aecdc03/NOTICE.md)。本批从 inventory 对码位，从 early10 摘取四栏珠字位，从 ms11 取英藏位置，从 crossings、paired_words 复核样本 11 至 20 的三栏。
- [mkpoli 拟音表](https://github.com/mkpoli/tangut-input/blob/0d10b6020a7020000a53ee22b55c7eda646755f8/app/data/tangut-entries.json.gz)，重合成短名 entries.json.gz。[nkay0 韵书数据](https://github.com/nkay0/Tangut-rhyme-dictionaries-data/blob/5feb1ef399041c2749a5c007f4850c6bd53a0c65/tangut%20rhyme%20dictionaries%20data.csv)，短名 rhyme.csv。原合成脚本校验输入指纹。本次使用既有样音，没有重跑合成。
- Andrew West 编 [Or.12380/1842](https://www.babelstone.co.uk/Tangut/Or_12380_1842.html)、[3909](https://www.babelstone.co.uk/Tangut/Or_12380_3909.html)、[3911](https://www.babelstone.co.uk/Tangut/Or_12380_3911.html) 对读表，摘取 8 处拼写供核对，未独立检阅 Stein 和 Tai 原著。查阅日 2026-12-25。
- 龚勋（2025），[西夏语调值问题](https://doi.org/10.30184/BCL.202506_18(1).0002)，中国语言学集刊 18(1)，33–58。仅列单字调值假说。
- [mkpoli 对各栏的来源说明](https://github.com/mkpoli/tangut-input/blob/0d10b6020a7020000a53ee22b55c7eda646755f8/data/README.md)。李、三宅栏经 Wiktionary 贡献者整理，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，此处选字、重排，原读音字符串保留。龚煌城栏取自龚勋编 [Tangut Pronunciation Database](https://doi.org/10.25365/phaidra.654)，2025-05-07，University of Vienna。[Limited Public Use](https://github.com/semakosa/tangut-pronunciation-db/blob/main/LICENSE-DATA.md) 只在此逐例引证及做内部计算，不公开批量转录、可逆映射或整库龚栏音库。nkay0 的韵书表未见整表再分发许可。合成近似音由 eSpeak NG 与 Praat 流程产生，未附引擎和权重。

## 衍生资料与试诵

- [开放两栏](data/open-readings.json) 直接取自 [Wiktionary 固定输入](https://github.com/mkpoli/tangut-input/blob/0d10b6020a7020000a53ee22b55c7eda646755f8/data/wiktionary/txg-readings.json.gz)，与合编表交集逐字比对。见[修订号与署名](docs/catalog.md)。[输入清单](reports/catalog.json)和[文献清单](reports/evidence.json)记录各自版本和 SHA-256。
- 原 120 路沿用交接 WAV。在此基础上以 Praat 重合成 20 份高降波形，见[调形、依赖和验收](docs/acoustics.md)。[逐项表](reports/acoustics.tsv)记录控制码、替换音及输入输出指纹。绝对频率由项目选定。
- 《将进酒》据李白原诗首四句的现代试译，提供者已确认有权公开原 AI 试诵及其音色。按原文件标签提取字头、分组和拟音。见[逐字校读](docs/recitation.md)。公开播放与原音色再授权是两项不同的权利，未包含声音模型和音色文件。
- 单条引证、衍生字体、开放两栏与第三方程序各按对应条款使用。仓库公开没有改变受限输入的使用条件。原编者未为整个交接包指定统一的再许可条款。

## 第四轮校读与等长实验

- 英、日、中维基词典贡献者的五套表和 36 条原条见[固定修订及指纹](reports/primary-followup.json)。[93 字原标记](reports/primary-followup.tsv)和[缺音表](reports/silent-fourth.tsv)经拆分、筛选和加注，以 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享。三站同表内容相同，不作独立旁证。
- 李范文 2012 年论文原页、字典补遗影印见[逐条校读及来源](docs/editions.md)。[合写](docs/abbreviations.md)和[词位、反切与图版](docs/fourth.md)仅引个例和定位，未分发第三方原图、词典或整表。UTN 42、N4724、N5217R、N5286 版本和指纹见[输入](reports/recovery.json)。
- [新合成的元音对照](audio/editions)、[由既有开放样音截取的等长对照](audio/windows)和[第四轮索引](reports/fourth.json)按 CC BY-SA 4.0 发布，来源、测量和波形指纹见[复算文档](docs/fourth.md)。不包含真人录制或第三方语音引擎程序。

## 第五轮补音与字位

- 两个西田读法据英语 Wiktionary 贡献者整理的[西田栏固定修订](https://en.wiktionary.org/w/index.php?oldid=79050798)。[合成与消融对照](audio/fifth)、[索引](reports/fifth.json)、[待核表](reports/silent-fifth.tsv)和[原条定位及注记](reports/loci.tsv)按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 发布。音节基线采用 eSpeak NG，另以 Praat、NumPy、SciPy 处理，未以引擎回显代替末段测量。理论线索、参数、反例和可复算记录见[第五轮报告](docs/fifth.md)。
- [West 检字索引及书影定位](docs/loci.md)、[三宅原表与勘误](docs/miyake5.md)只用于校读和必要的个例引证，不发布原书影、作者工作簿或受限整表。三宅 2011 年个例单列，未推及其他义项。[原表核对](reports/miyake5.tsv)保留版本、字位、调类与缺项判定。作者部分旧站以 HTTP 传输，指纹用于核对当次文件，不证明发布者身份。
- [留出音库复验](docs/onset5.md)使用第四轮等长档及单列对照，不含新录音或听者答案。

## 第六轮新增核对

- [三套转写核查](reports/secondary-six.tsv)和[剩余清单](reports/silent-six.tsv)按[固定修订](docs/secondary-sources.md)分组。英语 Wiktionary 贡献者的[西田](https://en.wiktionary.org/w/index.php?oldid=79050798)、[索氏](https://en.wiktionary.org/w/index.php?oldid=79050799)、[克氏](https://en.wiktionary.org/w/index.php?oldid=79050795)转写保留原串。选录和派生数据及 [audio/six](audio/six) 中的转写合成示例按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 提供，处理包括控制码转换、音高统一、频谱与时长实验及截窗。
- [西田记号](docs/nishida6.md)与[索氏旧符号](docs/sofronov6.md)参照三宅的 105 韵表、[索弗罗诺夫 2012](https://www.orientalstudies.ru/rus/images/pdf/b_popova_ed_2012_29_sofronov.pdf#page=4)及 [West 2024](https://www.babelstone.co.uk/Publications/Sofronov_2024_West.pdf)。三宅旧站 HTTP 缓存按固定字节核验，不能证明传输身份。没有转发原表或书影。
- [West 编克劳森字典](docs/new-source6.md)仅记检索坐标、版本问题和复算方法。[韵书和英藏资料核验](reports/audit6.json)给出原始链接和摘要，限制再分发的材料只作查核。原书索引不能单独确定读音。
- [紧张复测](docs/tense6.md)复用公开基线。第六轮[音段与负对照](docs/six.md)为同一合成器内的工程实验，不涉及新增真人录音。

## 字库与字形

- [inventory.tsv](https://raw.githubusercontent.com/mangooding/tangut-atlas/3c71b5020a42d712e45be0f770949ae13aecdc03/data/inventory.tsv) 据万彬上述十九订稿，提取全部行的码位并校对字符，不按拆字状态删行。校验和见 [核验记录](reports/font.json)。[Unicode License v3](assets/UNICODE-LICENSE.txt) 随附。
- [NotoSerifTangut-v2.170.zip](https://github.com/notofonts/tangut/releases/download/NotoSerifTangut-v2.170/NotoSerifTangut-v2.170.zip)，使用完整 unhinted TTF。The Noto Project Authors，2022。[SIL OFL 1.1](assets/OFL.txt)。派生字体 Tangut Voice Serif 1.000 保留原字体，另用其部件编排 32 个字，修改名称和元数据，输出单一 WOFF2，同依 OFL。未采用其他字体的受限轮廓。
- [补排表](data/composition.tsv) 按原字框的千分单位记录各部件的左、下、宽、高。构件参考 Andrew West 等的 [N5217R2](https://www.unicode.org/wg2/docs/n5217r2-Tangut-components-ideographs.pdf)、[N5286](https://www.unicode.org/wg2/docs/n5286_TwoTangutIdeographs.pdf)、[N5303](https://www.unicode.org/wg2/docs/n5303-additionalTangut.pdf)、[N5314](https://www.unicode.org/L2/L2025/25165-wg2-n5314.pdf) 及 mkpoli [主区](https://github.com/mkpoli/tangut-input/blob/7c6e2b7a5ef3b4eb5ce1dfe27dd05e3e5bc37303/data/tangut-newest-ids.tsv)与[补区](https://github.com/mkpoli/tangut-input/blob/7c6e2b7a5ef3b4eb5ce1dfe27dd05e3e5bc37303/data/tangut-supplement-ids.tsv)索引。
- 校样对照 Unicode [17 主区第 63 页](https://www.unicode.org/charts/PDF/Unicode-17.0/U170-17000.pdf#page=63)、[17 补区](https://www.unicode.org/charts/PDF/Unicode-17.0/U170-18D00.pdf#page=2)、[18 补区](https://www.unicode.org/Public/18.0.0/charts/PDF/U18D00.pdf#page=2)。U+18D14 外框作局部调整。此为排印方案，笔形、间架和异体仍待独立校订。
