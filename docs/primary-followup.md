# 主区残缺记录再核 · 2026-12-28

从第三轮[冻结清单](../reports/recovery.json)取 U+187ED 之前仍缺音的 121 字，其中 63 字原栏残缺，21 字有待辨的其他体系写法，37 字五表均未列。按码位顺序每批不超过 45 个字，以 MediaWiki API 的 query、revisions、主槽原文核对中、日、英维基词典。未查询到的页面仅代表查询时情况。未依缺条推断历史缺音。

## 反例与改正

- [三宅原模块](https://en.wiktionary.org/w/index.php?oldid=79050797)共 6,060 字。逐串对照[既有开放表](../data/open-readings.json)，5,967 条中压平串最后一位确为原下标数字。另 93 条末尾原来写 `<sub>?</sub>`，压平串最后一位却来自**前置上标**。其中 ⁰ 有 86 条，¹ 有 2 条，² 有 4 条，⁴ 有 1 条。均不可视作已知等别，上标也不代替独立调类证据。
- 例见 [𗇥](https://en.wiktionary.org/w/index.php?oldid=83304165) 和 [𗌕](https://en.wiktionary.org/w/index.php?oldid=66530866)，模块分别为 `⁴??<sub>?</sub>` 和 `²?ar<sub>?</sub>`。若直接提取压平后的末数会误标为四等和二等。保留原标记，等别未定。
- [93 字对照表](../reports/primary-followup.tsv)中 68 字音段本身含问号，25 字只在下标位置有问号。后者不能当作等别已知或已校读。93 字中 65 字落入本次 121 字待核组。另有少数音段含问号却有明确下标的原串，不能把“有下标”和“音段完整”等同。

## 三种语言版本的证据关系

[日语发音模板](https://ja.wiktionary.org/w/index.php?oldid=1887461)经[模块](https://ja.wiktionary.org/w/index.php?oldid=1875287)调用五个数据表。此次取中、日、英三站李、三宅、克恰诺夫、索弗罗诺夫、西田各表原始文本，按 UTF-8 字节比较，同一表的三站内容全部相等。[修订号和哈希](../reports/primary-followup.json)随附。这些表不能分别计为三份独立旁证。

查询到的英文原条 32 条，其中 27 条调用发音模板，5 条明记未知。日文 3 条均调用模板。中文 1 条为 [𗀦](https://zh.wiktionary.org/w/index.php?oldid=7655967)，与[英文同字](https://en.wiktionary.org/w/index.php?oldid=66524376)均记未知。保留原条中的 7 个 tya、7 个 tyb、1 个 wh 定位线索。例如 [𗃐](https://en.wiktionary.org/w/index.php?oldid=92349541) 的 wh 为 M07.242、tyb 为 38A65，𗌕 的 tya 为 19A24、tyb 为 19B41。尚未校对书影，不从行位推出读音。此轮该项可增独立盲测和可增试听的字头数均为 0。

## 复算

在项目根目录运行 `python scripts/primary_followup.py --fetch`。只需标准库，下载固定修订原文到 private/，已有缓存可省略参数。脚本核对原表内容、既有列、查询到的各原条和完整字段。未查到的页面没有修订号，不用未来的检索结果改写本次快照。数据按上列三站维基词典贡献者的固定修订转录、筛选、拆分和注记，依 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享。
