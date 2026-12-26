# Tangut Voice · 西夏语音研究

[打开研究页](https://mangooding.github.io/tangut-voice/) · [《将进酒》试诵](https://mangooding.github.io/tangut-voice/#poem) · [单文件离线版](https://mangooding.github.io/tangut-voice/offline.html) · [来源和许可](SOURCES.md)

独立的西夏语音研究项目。可按字形、拟音或码位检索 6,177 字，比较不同学者的拟音，试听 20 字的合成近似音并追查文献。历史调值未定，合成音只用来比较明确设定的读法。

## 从三个例子开始

- [𗿉 · 烟雾](https://mangooding.github.io/tangut-voice/#U+17FC9)　连看 01、02、03，比较反切上字的起音和下字的韵。切到「龚勋调形假说」试听候选高降。
- [𘚢 · 反切例外](https://mangooding.github.io/tangut-voice/#U+186A2)　本字调类 2，下字调类 1，另有「上」注。未经校勘，不能机械地照搬下字调类。
- [𗗚 · 海](https://mangooding.github.io/tangut-voice/#U+175DA)　切至「统一音高」，比较李、龚的 ŋ 与 g。第 17 字可比较 ś 与 dź。三宅为演示简读，末数不作声调。

## 公开成果

| 研究层次 | 可用结果 | 核查入口 |
| --- | --- | --- |
| 字形 | 6,177 个字头，单一原生 WOFF2，32 字以开放部件补排 | [逐字覆盖](reports/coverage.tsv) · [字形版本](reports/font-history.json) |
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
5. 重建网页后，在安装 Chrome 与 Edge 的 Windows 上运行 `python scripts/browser_check.py --out output/local.json`。追加 `--url https://mangooding.github.io/tangut-voice/` 可复验线上。手机视口只模拟布局和触控。

本项目只读引用万彬《西夏文造字谱》固定版本的数据字段，不依赖文字项目目录，不同步版本或回写原表。进度与限制见 [交接状态](handoff/STATUS.md) 和 [路线图](ROADMAP.md)。
