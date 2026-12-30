# 第五轮 · 两条西田试读和原书字位

2026-12-30。按[上轮 156 个缺口](../reports/silent-fourth.tsv)复查。本轮新增 2 个有明确来源的单字试音，全库 6,023 / 6,177 可听。[154 个字](../reports/silent-fifth.tsv)仍缺单字试音，其中其他体系待核 19 字、转写残缺 63 字、五栏均缺 72 字。新版本保留旧的失败记录。原书和转写都已经查阅，独立历史盲测为 0。

[逐字变化与指纹](../reports/fifth.json) · [原书 15 处核查](loci.md) · [三宅字表](miyake5.md) · [跨音库起音实验](onset5.md)

## 听哪一段

打开 [𘐃 lɑɦ](https://mangooding.github.io/tangut-voice/#U+18403) 或 [𗴶 lɔɦ](https://mangooding.github.io/tangut-voice/#U+17D36)，用「三段连听」比较同一个字。第一段是带 l 的元音基线，第二段保留周期声并混入有气息的尾段，第三段在相同位置逐渐去除周期声。三个版本的总时长和过渡前的音频内容相同。单字播放仅指第二段。

| 字头 | 西田栏原串 | Unicode 字书索引 | eSpeak NG 实际回显 | 新试音 |
|---|---|---|---|---|
| 𘐃 U+18403 | lɑɦ | N1966-236-07G | lˈɑ | [718 ms](../audio/fifth/9ad4251fb35f8c8779b480a3d9fcd0d993df1f27bf51edcee9361f5740327794.wav) |
| 𗴶 U+17D36 | lɔɦ | N1966-018-083 | lˈɔ | [557 ms](../audio/fifth/be7a63d8147d05a1c796f8724dfba21d36ff000908270ed49d9e2387a6f4fb1a.wav) |

依据是[英语维基词典贡献者整理的西田栏，修订 79050798](https://en.wiktionary.org/w/index.php?oldid=79050798)和[逐字原串](../reports/secondary-sources.tsv)。原著字书号取自 [Unicode 18](https://www.unicode.org/Public/18.0.0/ucd/TangutSources.txt)，仅作检索定位。未校西田全书原件。三宅[专文讨论该体系的末 ɦ](http://www.amritas.com/120929.htm)。其他体系对同式字的解释不同，不能据此改写西田的两条原串。没有补调类，李与三宅栏维持原记录。

### 为什么这次可以试读

[第三轮](../reports/recovery-probes.json)曾试图让引擎一次读出 lɑɦ，回显未达标。本轮仍不接受删尾或把 h 的回显写成 ɦ。按[预先写下的工程条件](tail-plan.md)将元音合成与末段处理拆开，明确把后者作为模型。用 [Klatt 对气流噪声和声道共振的说明](https://sail.usc.edu/~lgoldste/Ling582/Week%2013/Klatt1987.pdf#page=16)作为建模线索。声源混合、时长和门槛是项目参数。跨语言研究也提示浊音成分不能单独区分声门辅音和非模态元音，见 [Garellek 等](https://www.cambridge.org/core/journals/journal-of-the-international-phonetic-association/article/voicing-of-glottal-consonants-and-nonmodal-vowels/EB18DC56A817DDEB8DB1CC93274A0945)。这些研究均不提供西夏历史音值。

1. 先用 m、n 各接 ɑ 与 ɔ 作校准，再做 l。eSpeak NG 的 de 库，速度 108，音高参数 53，种子 1729。沿用 [Praat 统一到 135 Hz 的流程](../scripts/segments.py)，固定 22,050 Hz、单声道、PCM16。
2. 以原音最后一个有声帧为参照，向前 125 ms 开始过渡，前 35 ms 半余弦渐入。取参照点前约 145 ms 的 Hann 窗功率谱，用标准差 180 Hz 的高斯核平滑，1,100 Hz 以下按频率平方调低功率。按此包络给固定种子 1729 的白噪声着色，再匹配 8 ms 高斯平滑的局部 RMS，最后 12 ms 淡出。原声与噪声增益为 0.72 和 0.45。第三段将前一增益改为 0。未单独压缩或延长任何一段。
3. 复读最终 WAV，在末有声帧前 85 至 20 ms 的同一位置算去均值自相关，取 127–143 Hz 对应延迟内的最大归一化值。另测 Praat 周期帧。要求尾段至少 6 个有声帧，F0 中位数 127–143 Hz，周期性 ≥0.50 且比原音至少低 0.08。各组两个元音的中段 F1 必须相差至少 60 Hz，方向为 ɑ 高于 ɔ。

| 组合 | 基线和处理后 F1 差，Hz | ɑ 尾段周期性，原音 → 混合 → 去周期 | ɔ 尾段周期性，原音 → 混合 → 去周期 |
|---|---|---|---|
| m | 280.3 / 280.3 | 0.963 → 0.753 → 0.025 | 0.977 → 0.702 → 0.002 |
| n | 219.4 / 219.4 | 0.944 → 0.681 → 0.027 | 0.975 → 0.690 → 0.002 |
| l | 240.9 / 243.1 | 0.970 → 0.707 → 0.031 | 0.977 → 0.700 → 0.000 |

六个混合版本均达标，六组复制、反向和去周期声对照全部未通过。两字的混合尾段分别有 13、12 帧，F0 中位数约 135.00、134.87 Hz。原段和处理段使用不同的有声帧集合，中段 F1 取样可能略变。结果确认了工程目标中的周期声和扰动并存，不能区分气声元音与独立 ɦ，也不能证明听者可稳定辨认。详见[每段参数和音频指纹](../reports/breathy.json)。

## 书影、字表和起音的反例

- [𗃐](https://mangooding.github.io/tangut-voice/#U+170D0) 在《同音》乙 38A65 与《文海》杂 M07.242 涉及同格异索。三宅 2011 年把“腰”义关联到 ¹dʒɨw，后期字表仍有缺文。网页只对这一词位开放[统一音高对照](../audio/fifth/8507e0b6f634523d3a1c2e3a963c2f65446293d2b061be70a2d95700691fc0f5.wav)。采用 pl 库，回显 dʒˈɨw，未用于“驼背”义。原书查字可以检索 8 字、15 个编号。[定位及依据](loci.md)
- 对照三宅的原表和凡例，93 条保留的上标可另列为 86 未知、2 平、4 上、1 入，等别仍未知。调名不可当作具体音高或韵尾。U+17B70 另有同号异字。[逐条表](../reports/miyake5.tsv)
- 对[本机自测](https://mangooding.github.io/tangut-voice/#abx)的 16 对 ŋ/g，依次留出被测音库，早段频谱方向 16 对相符，后移窗 11 对相符、2 对反向、3 对未稳定。m/b、n/d 也满足早段判据，不能用该结果确认发音部位。自测答后显示对应结论。紧张标记仍可比较完整和等长模式，不计真人结果。[实测和反例](onset5.md)

## 复算与范围

合成前在本地提交 `4be3a28` 保存条件。起音条件见[带指纹的记录](onset5.md)。按 [SOURCES](../SOURCES.md) 准备公开固定版本及局部复核输入。核对书影与字表的方法分别见 [loci](loci.md)、[miyake5](miyake5.md)，三宅原址使用 HTTP，指纹只证明文件与当次下载一致。原工作簿和书影不随项目分发。已有核查表时，重建网页只需要标准库及发布文件。音频复算需安装项目合成依赖，跨平台差异请逐项核对。

```sh
python scripts/breathy.py
python scripts/onset5.py
python scripts/fifth.py
python scripts/build.py --audio audio
python scripts/build.py --audio audio --site output/fifth
python -m unittest discover -s tests
node tests/reader.cjs
```

[真机、真人和其他许可](pending.md)仍单列。
