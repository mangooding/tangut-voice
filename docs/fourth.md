# 第四轮 · 缺音字的版本对照和辨音自测

2026-12-28。全库 6,177 个字头，6,021 字可听，**本轮新增单字读法 0 个**。保留[逐条待核的 156 字](../reports/silent-fourth.tsv)，其中其他体系 21 字、原栏残缺 63 字、五栏均缺 72 字。12 个字另设文献对照，7 个页面可以听两版、分写或参照字。它们仍在缺音表内。既有页和图版均已见，独立历史盲测 0 条。

[核查条件](fourth-plan.md)于本地提交 `bec691e` 保存，未做外部预注册。[第四轮索引](../reports/fourth.json)记录来源、音频哈希和取舍。[上轮 171 字](recovery.md)和[当时留下的 156 字](../reports/silent-current.tsv)是冻结快照。页面和新报告在其上叠加校读，不回填原栏。

## 原表和书影

- [主区 121 字](primary-followup.md)逐一核对中、日、英维基词典。三站各自提供的五套表逐表同源，不能当作三份旁证。三宅栏 6,060 条中，93 条压平转写末数来自前置上标，等别未知。其中 65 字在缺音表。网站恢复原上标并显示 ₍?₎，另见[原串](../reports/primary-followup.tsv)。U+17F76、183F5、18477 的问号在音段内，原下标分别为 1、3、4，目录据此独立分列。没有从问号或上标推断读音。
- [6075–6077 逐版校读](editions.md)据李范文 2012 年原篇第 212 页和字典补遗第 722 页影印。保留 6074 误号、y 待读、ź 疑标。只给 [6077](https://mangooding.github.io/tangut-voice/#U+187EF) 开放两版元音对照。
- [合写与分写](abbreviations.md)据 UTN 42 等。可逐字听 [𘟰](https://mangooding.github.io/tangut-voice/#U+187F0) 和 [𘟲](https://mangooding.github.io/tangut-voice/#U+187F2) 的分写异文。三宅简读把两组分写合成为相同序列，不能用来验证首字等别。𘟳 单见，未强行展开。

### 《掌中珠》校字

[West 旧提案 N4724 第 20–21 页](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf#page=20)正文称甲本，图 25 题作乙本。[N5217R 图 24](https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf#page=29)列甲本 7A。这里按所注汉字「麽竭」的第二字核对，未消解版次矛盾。李范文 1994 年第 48 页用 𘀺，第 389 页及第 15 页勘误用 𘀹。两字在李栏均为 khja2，在三宅栏均为 kha4，各栏内部波形相同。West 在该词位括注 khja²，旧案还提出可能专门用作音注。按条件 3，仅供听两个替字，不能据此解除 [𘴏](https://mangooding.github.io/tangut-voice/#U+18D0F) 的缺音状态。

[蛇，旧案第 17–19 页](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf#page=17)对[新案第 30 页](https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf#page=30)。𘴐 在乙本，甲本残损，𗵆 śjɨj1 与 𗛐 śjịj1 不能合一。两控制码使用不同音库，仅作参照。[㘅，旧案第 13–16 页](https://unicode.org/L2/L2016/16095-n4724-tangut.pdf#page=13)对[新案第 31 页](https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf#page=31)。𘴑 只有一个可比较的替字 𗱔 xã1。以上均据提案引用或影印，未独立读全本。

### 同音组和韵表

- [N5217R 第 14–15 页](https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf#page=14)以 𗑓 dji¹、𗜜 ꞏjo² 给 𘟺 切出 djo²。《同音》同组另有 𗕧、𗜻 dwu² 和 𗷔 twu¹。页面只放参照字，不能用票数定音。
- [丁本 73b，N5217R 第 38 页图 33](https://www.unicode.org/L2/L2023/23246-wg2-n5217r2.pdf#page=38)联系 𘚈 tjụ²、𗜦 ljwị¹，提出 𘴖 tjwị¹。[N5286 第 7 页图 7](https://www.unicode.org/wg2/docs/n5286_TwoTangutIdeographs.pdf#page=7)另涉 𘴞，参照 𘚈 与 𗊏 njị²。两方案起音相近，介音和下字调类存在差别。不可互补。两幅左图长边 1160 px，在同一版面标 11 对锚点，逐一留出最大偏差 17.266 px，高于 6 px。两框中心映射距离 21.560 px，未超过三倍最大误差，一侧还落在扩展框内。同位置对照距离 2 px，亦未过。**不能可靠判定两框是否同位**，保留旧版的 𘴞 拟测标记，不把该音移给 𘴖。[坐标与误差](../reports/rhyme70.json)可复算。
- [N5286 第 3 页图 1](https://www.unicode.org/wg2/docs/n5286_TwoTangutIdeographs.pdf#page=3)字典明注 𘴝「聲韻不詳」，不补音。

## 6077 在合成中能否区别元音

eSpeak NG 1.52.0 的 es 库，速度 108、种子 1729，Praat 6.1.38 统一到 135 Hz。逐音比对引擎回显。以有声帧索引的中间 20% 测 Burg F1，中段两端向外取整，5 ms 步长、5 个共振峰、25 ms 窗、50 Hz 预加重。表中为 a 减 ə 的 F1 中位数差，单位 Hz。

| 配对 | 上限 4500 | 上限 5000 | 上限 5500 | 最少有效帧 |
|---|---:|---:|---:|---:|
| tak / tək | 325.35 | 289.56 | 285.81 | 9 |
| mak / mək | 281.10 | 263.13 | 259.90 | 14 |
| lak / lək | 294.79 | 276.79 | 272.80 | 12 |
| [tsjwak](../audio/editions/tsjwak.wav) / [tsjwək](../audio/editions/tsjwschwak.wav) | 305.48 | 291.65 | 278.28 | 16 |

四对都超过 80 Hz 且至少 3 帧有效，工程门槛通过。四次交换与八次复制均被拒绝。两版音长为 787 和 743 ms，还有其他线索。结果仅说明此引擎的两条输出存在预期方向的声学差异。[测量和哈希](../reports/edition-audio.json)给出全部八份 WAV。

## 自测的时长干扰

[打开 A/B/X 自测](https://mangooding.github.io/tangut-voice/#abx)。每轮在选定组内随机排列，每对一次，独立随机 A/B 顺序、X 身份。听完三段才能选择。可以重听或弃权，支持在本机导出含顺序、文件指纹、完成播放次数、答案和弃权的 JSON。更改选项、关闭或重开清空记录，页面不提交答案。在线版按需向站点请求音频，完整离线版可断网使用。X 重放原波形，不是独立合成或真人验证。

[追加判据](abx-check.md)在本地提交 `73bcdc5` 固定。22 对整音节的样本总数均不同，文件时长本身就能用于匹配。以各自最强 5 ms 帧为基准，步长 1 ms，−25、−35、−45 dB 三档下，16 对 ŋ/g 有 13 对、6 对紧张标记有 6 对的活动跨度同向相差至少 20 ms。三对例外是 es 音库中的 Nw'e、Nw'i、Nw'o。每条复制和衰减 6 dB 都未触发，交换顺序只反转差的符号。[原音实测](../reports/abx-duration.json)

看到时长结果后，以 `83d0778` 固定[等长档门槛](window-plan.md)。ŋ/g 截取活动起点起的 160 ms，紧张标记截取有声中点附近 160 ms。后者去除了词末，不能以此检验收尾。44 段均为 3,528 样本，淡变各 110 点。量化后相对目标 RMS 0.095 的电平误差均小于 0.001 dB，峰值最大约 0.631。组内三档活动跨度最大差约 3.99 ms，紧张组为 0。22 个复制对照均被拒绝，22 对均可供听。仍可能通过局部时序、音色等线索作答。没有真人结果，不能据此确认发音部位或发声状态。[逐段实测](../reports/abx-windows.json) · [起音反例](nasal.md) · [紧张标记反例](tense.md)

## 复算

网站构建只需标准库。复算测量使用仓库的合成依赖。固定 PDF 地址及指纹见[上轮输入](../reports/recovery.json)和[印本记录](editions.md)。将 N5217R、N5286 下载到 private/n5217.pdf、private/n5286.pdf。可用 Poppler 的 pdftoppm 分别加 `-f 38` 或 `-f 7`，均加 `-singlefile -scale-to 1160 -png` 核图。脚本使用手取坐标，不自动识字。网络核查仅第一步需要；已有缓存时去掉 --fetch。跨平台重合成如有字节差异，须重新核对波形和记录。

```sh
python scripts/primary_followup.py --fetch
python scripts/rhyme70.py
python scripts/edition_audio.py
python scripts/abx_duration.py
python scripts/windows_abx.py
python scripts/fourth.py
python scripts/build.py --audio audio
python -m unittest discover -s tests
node tests/reader.cjs
```
