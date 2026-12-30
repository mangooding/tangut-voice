# Tangut Voice · 西夏语音研究

[打开研究页](https://mangooding.github.io/tangut-voice/) · [《将进酒》试诵](https://mangooding.github.io/tangut-voice/#poem) · [单文件离线版](https://mangooding.github.io/tangut-voice/offline.html) · [来源和许可](SOURCES.md)

独立的西夏语音研究项目。可按字形、拟音或码位检索 6,177 字，其中 **6,026 字可试听**。扩库单字统一到 135 Hz，原来 20 字保留三栏三档。所有样音均为合成近似音，历史音值未定。

[𗏍 tshị](https://mangooding.github.io/tangut-voice/#U+173CD) · [𗬽 rǐẽ](https://mangooding.github.io/tangut-voice/#U+17B3D) · [𘅦 nɪ̭e](https://mangooding.github.io/tangut-voice/#U+18166)　按「依次连听」比较送气与紧张标记、鼻化和介音。另可在[起音对照](https://mangooding.github.io/tangut-voice/#U+175DA)切换整音节与等长起音，试听 ŋ/d 反例。查克劳森字典可搜 [#5276](https://mangooding.github.io/tangut-voice/#U+17252) 等条号。

[𘐃 lɑɦ](https://mangooding.github.io/tangut-voice/#U+18403) · [𗴶 lɔɦ](https://mangooding.github.io/tangut-voice/#U+17D36)　按「三段连听」比较同一个字有无气尾、去掉周期声的差异。两条均为西田栏的工程试读。

[原书查字](https://mangooding.github.io/tangut-voice/#U+170D0)　支持按《同音》《文海》的 15 处原书编号检索。𗃐 仅开放“腰”义拟音对照，未补入常规单字栏。

[试听 lde](https://mangooding.github.io/tangut-voice/#U+173CC) · [补区反切](https://mangooding.github.io/tangut-voice/#U+18D1F) · [紧张标记四档对比](https://mangooding.github.io/tangut-voice/#U+1732D) · [ŋ 与 g](https://mangooding.github.io/tangut-voice/#U+175DA) · [两栏连听](https://mangooding.github.io/tangut-voice/#U+17002)

[辨音自测](https://mangooding.github.io/tangut-voice/#abx)　可在完整音节和 160 毫秒等长片段间切换，比较 16 组 ŋ/g 和 6 组紧张标记。整音节中 19 组有稳定时长线索。答题记录留在本机，可自行导出。

[6077 两版对听](https://mangooding.github.io/tangut-voice/#U+187EF) · [合写与分写](https://mangooding.github.io/tangut-voice/#U+187F0) · [《掌中珠》替字](https://mangooding.github.io/tangut-voice/#U+18D0F) · [三宅等别未定](https://mangooding.github.io/tangut-voice/#U+171E5)

原 171 个缺音字经[第三轮](docs/recovery.md)补入 15 字。[第四轮](docs/fourth.md)复核转写与版本，[第五轮](docs/fifth.md)新增两字，另核三宅 93 条未知等别读音的调类。[第六轮](docs/six.md)新增 3 字，尚有 [151 字缺单字音](reports/silent-six.tsv)。实验对照不计新增字头。另见[真机、真人和授权事项](docs/pending.md)。

## 原三栏精听的三个例子

- [𗿉 · 烟雾](https://mangooding.github.io/tangut-voice/#U+17FC9)　连看 01、02、03，比较反切上字的起音和下字的韵。切到「龚勋调形假说」试听候选高降。
- [𘚢 · 反切例外](https://mangooding.github.io/tangut-voice/#U+186A2)　本字调类 2，下字调类 1，另有「上」注。未经校勘，不能机械地照搬下字调类。
- [𗗚 · 海](https://mangooding.github.io/tangut-voice/#U+175DA)　切至「统一音高」，比较李、龚的 ŋ 与 g。低频周期时长未能区分这两个起音，见[反例](reports/legacy-segments.md)。三宅为演示简读，末数不作声调。

## 公开成果

| 研究层次 | 可用结果 | 核查入口 |
| --- | --- | --- |
| 字形 | 6,177 个字头，单一原生 WOFF2，32 字以开放部件补排 | [逐字覆盖](reports/coverage.tsv) · [字形版本](reports/font-history.json) |
| 第二轮扩库 | 新增 5,986 字，去重后 1,440 份 WAV。其中 4,788 字有两种不同样音，1,113 字两栏共用一条 | [逐字索引](data/listening.json) · [分批结果](reports/expansion.json) · [再检](reports/recheck.json) |
| 第三轮补音与音段 | 7 字其他体系、8 字新增文献，另设 6 组紧张标记实验和 1 组起音实验 | [补充索引](reports/recovery.json) · [ŋ/g](docs/nasal.md) · [紧张标记](docs/tense.md) |
| 第四轮对照 | 12 字文献对读，6077 两版元音实验，22 对完整音节与 22 对等长片段 | [原串校读](reports/primary-followup.tsv) · [版本依据](reports/fourth.json) · [时长干扰](reports/abx-duration.json) · [等长复测](reports/abx-windows.json) |
| 第六轮复核 | 19 字 22 条转写、54 字克劳森条号与起音交叉配对反例 | [核查与复算](docs/six.md) · [逐字清单](reports/secondary-six.tsv) · [书内位置](docs/new-source6.md) · [紧张标记](docs/tense6.md) |
| 第五轮校订 | 两字有声气尾试听，8 字 15 处字位核查，93 条调类核对，16 组起音留出音库复验 | [新索引](reports/fifth.json) · [书影定位](docs/loci.md) · [三宅字表](docs/miyake5.md) · [起音](docs/onset5.md) |
| 开放拟音 | 李范文 6,001 字，三宅 6,060 字，至少一栏非空 6,069 字，含原栏存疑写法 | [开放数据](data/open-readings.json) · [重号与冲突](reports/catalog-review.tsv) |
| 三栏对读 | 20 字 × 3 栏 × 3 种调形，180 路共 102 种波形。龚煌城栏按授权范围逐例引证 | [样本](data/readings.json) · [候选档](data/candidate.json) · [李栏合辑](recordings/西夏听字-李栏20字.mp3) |
| 文献 | 藏注 8 字次、掌中珠定位 11 字、反切 8 例，独立盲测 0 条 | [文献复核](docs/evidence.md) · [亲属语线索](docs/comparative.md) · [规程](PROTOCOL.md) |
| 声学 | 基频、时长、峰值、F1/F2 与起声时间复核 | [实验](docs/acoustics.md) · [逐路表](reports/acoustics.tsv) · [VOT](docs/vot.md) |
| 连读 | 《将进酒》现代试译 4 句、34 字次，AI 男声试诵 | [逐字核验](docs/recitation.md) · [原 MP3](recordings/将进酒-西夏语男声试诵.mp3) |

进入「全部 6,177 字」可逐页浏览。网站按需加载去重音频，页尾可下载单个 HTML，直接打开即可离线检索、听音、查看逐字对照。外部文献链接需联网。当前没有真人实录。

## 重建和验证

在项目根目录使用 Python 3.12 和 Node 18 或更高版本。基础网页重建不需要联网。按需安装 `requirements.txt`（字体、浏览器检查）和 `synthesis/requirements.txt`（声学及合成）。从 MP3 恢复试译需要 FFprobe。未提供本地研究输入时，测试会标出跳过的复算项。

```sh
python scripts/build.py --audio audio
python scripts/build.py --audio audio --site output/site
python -m unittest discover -s tests -v
node tests/reader.cjs
```

公开站点由 [Pages 工作流](.github/workflows/pages.yml) 测试后构建。输出目录应为空。省略 `--audio` 时请用 `--out notes.html` 另存无音频研究页。站点媒体按内容 SHA-256 命名，播放时才请求；离线版按字节去重后内嵌。

### 按研究步骤复算

1. 用 `python scripts/check_font.py` 复算新字体的覆盖和缺字清单。如需重制字体，按 [SOURCES](SOURCES.md) 将 inventory.tsv 和 Noto 发布压缩包放入 private/，依次运行 `python scripts/inventory.py`、`python scripts/make_font.py`、`python scripts/check_font.py --history`。历史对照需含 72de0b6 的 Git 历史。
2. 用 `python scripts/catalog.py --fetch` 获取固定版本输入并校验哈希。参阅[字段和审查规则](docs/catalog.md)。完整版仅供本地复核，不要分发 private/、受限表或其可逆导出。
3. 执行 `python scripts/evidence.py --fetch` 核对西夏字、藏文转录与文献位置。输入齐备后两项均可省略 `--fetch`。
4. 用 `python scripts/acoustics.py` 从已交付 WAV 重制候选音并复测，再执行 `python scripts/vot.py` 和 `python scripts/recitation.py`。如从 eSpeak NG 重合成原 120 路，请在独立的 synthesis 副本中运行 `python render.py`，复核 kit 输出后再决定是否采用，详见[首批记录](handoff/original-notes.txt)。
5. 按[扩库复算](docs/expansion.md)依次验证探针、重建三批音频、复验被拒项并导出缺音表。
6. 如要重做第三轮研究，按[逐字审查与复算](docs/recovery.md)、[起音复验](docs/nasal.md)、[紧张标记实验](docs/tense.md)执行。只构建播放器无需重新合成。
7. 第四轮按[复算流程](docs/fourth.md#复算)核对五表、韵书图版、版本元音及自测时长干扰。
8. 第五轮的气尾校准、起音复验和证据导出见[复算与范围](docs/fifth.md#复算与范围)。
9. 第六轮来源核查、介音、紧张标记和起音迁移实验见[复算与范围](docs/six.md#复算与范围)。
10. 重建网页后，在安装 Chrome 与 Edge 的 Windows 上运行 `python scripts/browser_check.py --out output/local.json`。追加 `--url https://mangooding.github.io/tangut-voice/` 可复验线上。手机视口只模拟布局和触控。

本项目只读引用万彬《西夏文造字谱》固定版本的数据字段，不依赖文字项目目录，不同步版本或回写原表。进度与限制见 [交接状态](handoff/STATUS.md) 和 [路线图](ROADMAP.md)。
