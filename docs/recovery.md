# 从 171 个缺音字逐条复核

本轮新增 **15 字**，其中其他体系 7 字，新文献 8 字。全库 6,021 / 6,177 字可以播放至少一种有出处的合成近似音，另 156 字未放音。每个字只计一次，练习音和声学对照不计入覆盖数。页面按来源保留原串。未把新音写入李范文、龚煌城或三宅原栏。新增读法均为工程演示，目标 135 Hz。

[本轮放行表](../reports/recovered.tsv) · [156 字待核表](../reports/silent-current.tsv) · [原始 171 字](../reports/silent.tsv) · [逐字记录、输入指纹和实测](../reports/recovery.json) · [ŋ/g](nasal.md) · [紧张标记](tense.md)

| 原分组 | 核对字头 | 可播 | 仍缺 |
| --- | ---: | ---: | ---: |
| 其他体系转写 | 28 | 7 | 21 |
| 残缺或疑标 | 63 | 0 | 63 |
| 五栏均缺 | 80 | 8 | 72 |

## 先核其他三体系

[逐条核对](secondary-sources.md)的 31 条原串均按固定版本复核，仅忽略末数的同式对照未用来补原字的调类。五条带疑标。U+17266、17462、1754A、18148、183F5 有同式例和明确的工程替代。U+183F5 只演示克恰诺夫写法，李栏仍缺起音。西田 U+18403 的 lɑɦ 没有合格回显，拒绝删去 ɦ 后按 la 补音。这个失败只针对本次试用的控制码。

U+173CC、185B2 同为索氏 lde。[首试](../reports/recovery-probes.json)中 es 回显 lð，不能检验 ld。保留失败，再按[复验顺序](ld-retest.md)不插停顿，比较 ld/l 在 e、a、u 前的能量凹陷。[三音库复验](../reports/ld-retest.json)均过工程门槛，取第一组 en。相对于 l，三环境差值依次 59.90、55.46、56.78 dB，复制和反向均未通过。这只说明引擎产生可检出的能量间断，不能由此证明发出的音一定是 d，也不能认定历史上有同样的复辅音。两个字共用一条新波形。

## 残缺与新来源

- 63 字中 55 字三宅栏只余问号及末数 0，另 8 字有部分起音、韵尾或末数。逐字保留原文，未把不同体系残片拼成一个音节。用 [Unicode 18 的来源索引](https://www.unicode.org/Public/18.0.0/ucd/TangutSources.txt)给全部 171 字补入 kTGT_MergedSrc。编号用于查字典，不能直接发音。
- [八体系汇编的来源声明](https://github.com/mkpoli/ids-input/blob/e6973384cf9ffc838ab0fb329521494bd340dffd/data/README.md)表明存在多种上游许可。索引对上 147 字，10 字在额外栏位有非空且不含问号或连字符的线索。这只用于寻找原件，不作音源，不公开混合表。龚勋与龚煌城的受限表也未加入扩库。本批所查字例不属于独立盲测。
- [N4724 第 2–3 页](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf#page=2)图 1、2 的 6075–6077 有起音或元音记号差异，另有编号误植和字形问题。末 k 高频活动延后在三个测试环境中均超过 90 ms，仍无法排除 U+187EF 的元音分歧。U+187F0、187F2、187F3 为转写缩合问题，未作单音节处理。
- [UTN 42 第 19–23 页](https://www.unicode.org/notes/tn42/tn42-2.pdf#page=19)对 U+18307 与 U+187F1 分字，按所引 ku 单列后一字的示范，保留克氏异说提示。曾合并的形体不可盲目继承同一读音。第 24–37 页的另外六字没有直接用于补音。
- [N5217R 第 2–3 页的字头表](https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf#page=2)与 Unicode 来源编号交叉定位。第 16–17 页 U+187FB、187FC 各有反切。第 26–27 页 U+18D0C、18D0D 的两个调类候选音段相同，只演示共同音段。第 44 页对 U+18D1C 有明确的碑文位置及对应异体，仅演示该处。第 14 页 U+187FA 的反切与同音组不一致，暂不选择。提案中只疑似异体、误书、切字难辨或借组推音的其余条目继续隔离。
- [N5286 第 7 页图 6](https://www.unicode.org/wg2/docs/n5286_TwoTangutIdeographs.pdf#page=7)明确列出韩小忙对 U+18D1E 的拟测。网页保留拟测属性和下点省略提示。第 3–6 页 U+18D1D 在不同版本间识字有分歧。[N5303 第 3 页](https://www.unicode.org/wg2/docs/n5303-additionalTangut.pdf#page=3)将 U+18D1F 与 U+17A11 作为同音异构字讨论，保留两字，无编码合并。[N5314 第 4 页](https://www.unicode.org/L2/L2025/25165-wg2-n5314.pdf#page=4)对 U+18D20 的切上字只有暂拟辨认，仍不放音。

## 复算与使用范围

使用 Python 3.12 和 [固定音频依赖](../synthesis/requirements.txt)。输入网址和 SHA-256 列在[补音脚本](../scripts/recover.py)的 SOURCES，原件置于 private/ 对应文件名，另准备[原三体系汇编](secondary-sources.md)。不需任何受限龚栏输入。[准入方案](recovery-plan.md)在 e7022b2 固定，ld 复验方案在 5628c2f 固定。逐页文献判读属于人工核录步骤，脚本核验输入指纹、已录结论、锚字、回显和波形。首次的西田尾音码为 h<。末 k 只用于对比实验。

```sh
python scripts/secondary_sources.py
python scripts/recovery_probes.py
python scripts/ld_retest.py
python scripts/recover.py
python scripts/review_queue.py
python scripts/build.py --audio audio
python -m unittest discover -s tests
node tests/reader.cjs
```

先前 6,006 字的索引和待核表仍为原实验的冻结输入。按 reports/recovery.json 的 records 查询本轮说明及页码，reading 按来源、转写、控制码、原修订号排列。非 Wiktionary 文献使用 source 而不伪造修订号。releases 记录 14 种实际复用或新增的波形、参数和 SHA-256。仅需核查网页时，公开仓库即可离线重建。来源和许可见 [SOURCES](../SOURCES.md)。
