# 𗗚 的 ŋ 与 g 能否靠起音分开

第 08 字原统一档的低频周期时长均为 75 ms。[前次测量](../reports/legacy-segments.md)未找到预期方向的差。此次在同一字再次遇到反例。合成器的起音时序可以复现，幅度预测没有跨环境成立。保留[李栏原音](../audio/08_U+175DA_Li_flat.wav)和[龚栏原音](../audio/08_U+175DA_Gong_flat.wav)，未以新音替换。使用的是已见个例，历史盲测可计入 0 条。

## 幅度预测与跨环境反例

[测量方案](nasal-plan.md)及[配对范围](nasal-library-plan.md)先在工作区确定，随后记录于 `92f536d`，未做外部预注册。用项目既有 135 Hz 管线生成受控音节。以每个文件自身的活动起点为零。三种活动门限都须通过。表中取 −32 dB，完整判定见[逐帧窗口结果和哈希](../reports/nasal.json)。

| 同音库比较 | g 减 ŋ 的高频最大上升量，要求 ≥6 dB | ŋ 减 g 的早段低频强度，要求 ≥3 dB |
| --- | ---: | ---: |
| 第 08 字 ŋjow / ɡjow，旧 es | −6.65 | −2.28 |
| 实验 es [ŋa](../audio/nasal/es-ng-a.wav) / [ɡa](../audio/nasal/es-g-a.wav) | +12.74 | +0.94 |
| 由 a、i、u 选出的 de [ŋjow](../audio/nasal/de-ng-jow.wav) / [ɡjow](../audio/nasal/de-g-jow.wav) | −9.15 | +0.33 |

- a、i、u 三个环境中高频上升差的最小值依次为 es 4.64、en 23.46、de 24.33、pl 10.68 dB。en 和 de 的 ŋ 侧没有超过当前功率门限的候选帧，方案设为零，因此分高也可能由门限造成。只复验排序首位的 de。换到 jow 时方向反转，未达到替换条件。未因结果改选音库。
- [首次扩库](https://github.com/mangooding/tangut-voice/blob/b604552d733f1427f6b5cda4492901a073c4eebb/data/listening.json)有 16 组同音库、控制码与目标只差首音的 WAV。瞬态指标达到 5 组、未达到 11 组，其中 2 组反向也达到 6 dB。低频强度只达到 1 组。两项均无弃权。不能把任何一项作为全库通用的验音标准。复算相同后缀并不等于找到相应古代词汇的最小对立。
- 同码第 10 字两项均为零。复制、交换标签和整体衰减 6 dB 的检查见报告。另在[非语音反例](../tests/test_nasal.py)中，135 Hz 正弦加上从 90 ms 后开始的 3 kHz 分量，相对于原正弦即可通过上升差要求。瞬态指标对突然出现的高频敏感，不能单凭这一数值确认塞音。

## 追加检验时序

第 08 字最大上升点相对活动起点分别为 77.53 和 32.49 ms。看到结果后才提出[时序假说](nasal-timing-plan.md)，在另外四组受控音节复查。es 音库下，接 je、ji、ju、jə 时，ŋ 侧比 g 侧均晚约 45 ms，超过预先选定的 20 ms。复制同音及前补 30 ms 静音后，相对时差均为零。**mje / bje 也晚约 45 ms，nje / dje 晚约 37 ms**。这个线索不能判定软腭部位，可能来自引擎的时序模板。窗口步长 1 ms，报告小数保留采样偏移，不能据此要求同等精度的语音边界。[控制和结果](../reports/nasal-timing.json)

鼻音频谱和元音过渡共同影响实验判别，相关研究涉及英语 m、n，参见[鼻音声学研究](https://pubmed.ncbi.nlm.nih.gov/3611512/)。塞音突发段的辨音作用随元音而异，参见[荷兰语听辨实验](https://pubmed.ncbi.nlm.nih.gov/8969486/)。这些研究只提供测量思路。本项目数值门限自行设定，未用上述人声材料训练或验证西夏语。

## 复算

在项目根目录使用 [固定依赖](../synthesis/requirements.txt)，依次单独运行下列命令。合成按固定顺序，eSpeak NG 1.52.0，种子 1729，速度 108。报告保存引擎转写、活动窗、质量检查、参数、依赖和源文件指纹。新制 38 条工程样音存于 [audio/nasal](../audio/nasal)，不增加字头覆盖。正文只引用既有的第 08 和 10 字。未使用整库龚煌城数据。

```sh
python scripts/nasal.py
python scripts/nasal_timing.py
python -m unittest discover -s tests -p test_nasal.py
```
