# 已见材料复核 · 2026-12-27

## 一条不带条件的规则遇到反例

若直接把《文海》反切下字的调类移给本字，八个样本中有七例相符，一例不符。𘚢（U+186A2，Z.19.232）调类为 2，下字 𗒢 为 1。原数据另附反切注「上」，须保留此注并复核原书。不能据此把本字改为平声，也不能把这一次不符当作某家构拟失败。

按 [nkay0 固定版本说明](https://github.com/nkay0/Tangut-rhyme-dictionaries-data/blob/5feb1ef399041c2749a5c007f4850c6bd53a0c65/README.md)，取第 13、22、23、27–29 列（从 0 开始）。八例本字与上字的《同音》声母组均相同，本字与下字的综合韵号也均相同。声母组内可有多种声母。八例中 𗿉 和 𗍥 互作上字，同一张表内的关系不作为独立证据。每条记录中的三个序号依次指本字、上字、下字。

## 藏文注音

逐位置核对 Andrew West 的三份转录表。八处均与现有样本一致，未检阅图版、Laufer 原稿和 Tai 原著。网页的一处拼写由多人转录仍只算一处。

- [Or.12380/1842](https://www.babelstone.co.uk/Tangut/Or_12380_1842.html) 中 𗍥 在 02:09、08:23 均录 rgi。11:11 的 Stein 1928 栏（表头归于 Berthold Laufer）作 rgo，Tai、West 作 rgi。保留两读，待图版复核。
- 𗴺 在 1842、[3909](https://www.babelstone.co.uk/Tangut/Or_12380_3909.html) 和 [3911](https://www.babelstone.co.uk/Tangut/Or_12380_3911.html) 共四处作 ma。抄手及其标记介音的稳定性未证实，不能用来裁决 mja 与 ma。3910 与 3911 暂合为一组。
- 3909 的 02:20 有 𗑉，Tai 作 d.mi，West 作 dmi。保留标点，转写差异是否对应语音差异未决。

## 《掌中珠》与同源词

逐字对照万彬《西夏文造字谱》[十九订稿 early10](https://github.com/mangooding/tangut-atlas/blob/3c71b5020a42d712e45be0f770949ae13aecdc03/data/early10.tsv)，取四类位置复核 [样本](../data/readings.json)（编排依 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。20 字中 11 字有位置。正文夏词 15、正文左注 7、俄影夏词 23、俄影左注 10。夏词为词条，左注为标汉字音的西夏字。版本间可能重合，没有据位置判读对音。亲属语言尚无已独立核实的同源词对。

## 复算与计分边界

运行 `python scripts/evidence.py --fetch` 仅补取缺少的输入，校验原始字节的 SHA-256，再逐行核对。已缓存时可去掉 `--fetch`。输入版本、逐例结果和分母见 [evidence.json](../reports/evidence.json)。网页更新导致指纹不符时脚本停止，须先审阅差异。

[登记表](../data/trials.tsv) 仍只有表头。没有保管者封存的独立留出组，合格盲测 0 条，命中率未定义。脚本拒绝已见、同源和未经核实的新增组，不自动认可自报的冻结提交。将来按[规程](../PROTOCOL.md)核验抄本与抄手分组、材料独立性、保管与冻结顺序后再另行计分。
