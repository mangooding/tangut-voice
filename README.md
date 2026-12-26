# 西夏语音研究 · tangut-voice

独立项目 Tangut Voice · [打开研究页](https://mangooding.github.io/tangut-voice/) · [下载离线版](https://raw.githubusercontent.com/mangooding/tangut-voice/main/index.html)

可直接打开 index.html。全库 6,177 字可输入、复制、按码位检索；其中 20 字有三栏合成近似音。可选「补排 32 字」查看新字形。全库范围以万彬《西夏文造字谱》固定清单为准。合成音不能证明历史音值。

## 先听哪几个字

1. 按 01、02、03 的顺序听“烟雾”和反切上下字。比较起音与韵调的关系。
2. 选“李龚有异”，打开“统一音高”。第 08 字比较 ŋ 和 g，第 17 字比较 ś 和 dź。三宅栏用演示简读，末数不作声调。
3. 选“英藏注音”。在 02 号字看 1842 号写本第 11 行第 11 位。Stein 录 rgo，Tai 与 West 录 rgi。此处留作原图复校，不按人数表决。

## 范围

| 核对内容 | 当前覆盖 | 解释 |
| --- | ---: | --- |
| 试听字头 | 20 | 全部码位与十九订稿 inventory 表吻合 |
| 三栏拟音 | 60 项 | 沿用五订稿试听样本，后十字另核十九订稿 crossings 与 paired_words |
| 两种音高 | 120 个文件，82 段不同波形 | 相同映射共用音频，播放器保留栏位 |
| 《文海》反切 | 8 字 | 韵表摘录，未逐条回校原书 |
| 《掌中珠》字位 | 11 字 | 分列正文与俄影、夏词与左注。未判读汉字对音 |
| 英藏注音 | 3 字、8 字次 | 逐项对 West 在线转录表，未校原件 |
| 独立盲测 | 0 条 | 所有已见注音只供复核 |

原演示调使用人为音高曲线。统一音高的目标为 135 Hz。展示的基频来自旧试听包的 Praat 测量值，音标字段是合成器对控制码的转写。两者不能证明历史音值。没有纳入《将进酒》连读、人声录音或亲属语言的实测结果。

## 本地复算

Python 3.10 及以上可直接从本项目重建。Node 18 及以上可跑交互逻辑测试。无需下载原文字库。

```sh
python scripts/build.py --audio audio
python -m unittest discover -s tests -v
node tests/reader.cjs
```

不带音频的研究页可用 `python scripts/build.py --out notes.html` 单独生成。Node 测试模拟播放结束事件，逐一比较页面选中的字节和对应 WAV。实际扬声器与浏览器播放策略需在目标设备确认。

- data/readings.json 保存样本、拟音、音频参数和证据位置。code 是 Unicode 码位，n 仅为本批样本序号。cols、clips 均按李范文、龚煌城、三宅排序。f 与 ff 分别是原演示调与统一音高的首尾测量值。check 标明复核过三栏的表。
- data/glosses.tsv 按码位和馆号行位记录转录。横线表示该引表未列。Tai 栏在 1842 号对应 TCP2008，3909、3911 号对应 TCP2009。保留 d.mi 的原记号。
- synthesis 保存首批试听包的可选合成脚本。若要从头合成，另拷该目录，在隔离环境按 requirements.txt 安装依赖，准备 FFmpeg 和 SOURCES.md 指定的两份输入，运行 python render.py。输出到 kit，需另行复核才可替换。该流程与重建网页相互独立。
- 研究方法见 PROTOCOL.md。资料版本和许可见 SOURCES.md。

## 与文字项目的边界

单独维护版本、源码、实验和录音。只读引用固定版本的公开字段，运行和重建均不依赖文字项目目录。不回写研究表，不同步发布，不修改文字项目的版本号。

## 全字库检验

安装 requirements.txt 所列依赖。用 `python scripts/check_font.py` 复算[逐字表](reports/coverage.tsv)与[缺字表](reports/missing.tsv)。如需从上游重建，按 [SOURCES.md](SOURCES.md) 将 inventory.tsv 与 Noto 发布包放在 private/，依次运行 `python scripts/inventory.py`、`python scripts/make_font.py`、`python scripts/check_font.py --history` 和上方网页构建命令。历史对照需要保留 Git 提交 72de0b6。

已安装 Chrome 和 Edge 的 Windows 主机可运行 `python scripts/browser_check.py --out output/browser.json`，追加 `--url https://mangooding.github.io/tangut-voice/` 测公网。手机视口只模拟布局和触控。阶段验收、失败与待办见 [STATUS](handoff/STATUS.md)。
