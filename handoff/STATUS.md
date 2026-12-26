# 西夏语音研究交接 · 2026-12-27

[公开站点](https://mangooding.github.io/tangut-voice/) · [独立仓库](https://github.com/mangooding/tangut-voice) · [试听两栏](https://mangooding.github.io/tangut-voice/#U+17002)

## 第二轮 · 单字试听

- [冻结方案](../docs/segment-plan.md)在本地提交 a0e6565。15 项指定对立检查通过，9 个交换或复制对照均被拒绝，另列 4 对同码反例。旧第 08 字两段低频周期时间同为 75 ms，该指标无区分力。未做独立历史盲测。详见[实验与复算](../docs/expansion.md)。
- 逐批覆盖 125/128、998/1,024、6,001/6,177。修复 5 组控制码恢复李栏 109 个栏位，另有 2 组仍拒绝。补入 5 字其他体系读法，逐字列明来源。最终 6,006 字可听，1,542 份可播放 WAV 按内容去重。原 20 字保留三档，扩库 5,986 字采用统一音高。没有把三宅末数当调类。
- [剩余 171 字](../reports/silent.tsv)中 28 字先核其他体系，63 字校核残缺或疑标，80 字须找新来源。原始条目不推断、不覆盖。下一项先核 28 字的转写，重新设计第 08 字鼻音与塞音的可证伪测量。[设备、参与者及授权](../docs/pending.md)独立跟踪。
- [网页提交](https://github.com/mangooding/tangut-voice/commit/3fbf82c4ee20909588b2e03696029f1ad0dec14b)。24 项本地 Python 测试通过。Node 核对三档 180 条路径、扩库索引和所有扩库 WAV 字节。本机 [Chrome 与 Edge 离线验收](../reports/browser-local.json)还包括两种手机模拟视口。单文件 57,654,056 字节，GitHub 提示超过建议大小，保留以便直接离线使用。网站首页单独构建，音频按需请求。

- [GitHub Pages 构建与部署](https://github.com/mangooding/tangut-voice/actions/runs/52011817718)均通过。[无参数匿名复验](../reports/browser-downloads.json)覆盖首页 817,856 字节、离线版及 U+17002 两条和 U+17070 一条 WAV，全部返回 HTTP 200，与本地构建 SHA-256 一致。工作流中上游上传组件有 Node 20 弃用提示，本次运行成功。
- [线上浏览器验收](../reports/browser-https.json)与本地使用同一组测试。Chrome 159、Edge 154 及 Chrome 模拟 Pixel 7、iPhone 15 均以完整自定义字体排出 6,177 字，未出现页面横向溢出。每组收到 12 次可信播放结束事件，含原样本三档、新增双栏及补充读法。U+18D20 无误放按钮。原 MP3 可播放并能从试诵跳到字页。未用此结果代表真机或实际听感。

## 首轮交付存档

[首轮部署记录](https://github.com/mangooding/tangut-voice/actions/runs/52008742064)。以下各项仅叙述扩库前的版本。

项目从 bundle 恢复基线 d692989298ce02f28a7694050b1f16bc69d2f3f9 与 v0.1.0。交接包清单 149 项 SHA-256 全部一致。72de0b6 接续交接版工作树。保留二十字原始数据、120 份 WAV 和两份 MP3。文字仓库仅按固定提交读取，未改动。下列公开网页对应语音库 f387c270abada16aa81feff05b8f8f92d85fb5ee。

## P0-01 · 字形与发布

- 对万彬《西夏文造字谱》十九订稿 inventory 的全部 6,177 行校验字符与码位，未删减异体或未拆分项。交接 Noto 2.001 仅覆盖 6,136 字，官方 2.170 覆盖 6,145 字。用 OFL 部件补排 Unicode 17 新增的 30 字和 18 新增的 2 字。校样发现 U+18D14 碰笔，已调整。现有 6,177 个不同、非空、正字宽的原生字形，缺字 0。见[历史缺字](../reports/font-history.json)、[核验参数](../reports/font.json)、[缺字表](../reports/missing.tsv)和[补排坐标](../data/composition.tsv)。字形仍需独立校订。
- [初版匿名 HTTPS 验收](https://github.com/mangooding/tangut-voice/blob/af6f612952bda30378747a0730e0d0a3daf9242b/reports/browser-p0.json)后扩充功能，再验[最终线上页](https://github.com/mangooding/tangut-voice/blob/af6f612952bda30378747a0730e0d0a3daf9242b/reports/browser-https.json)和[离线版](https://github.com/mangooding/tangut-voice/blob/af6f612952bda30378747a0730e0d0a3daf9242b/reports/browser-local.json)。匿名 HTTP 200。在线 HTML 234,730 字节，SHA-256 为 `c27c32fd1473d8a15e01ef9c19e71bcd462d545e370d2b437da97e30d4d8f986`。离线 HTML 5,258,526 字节，SHA-256 为 `94975b8d85590be18ff19764bf8bd34a39e4473b3defa499acf1e2785bb47e5a`。二者分别与本地构建一致。
- Windows 10.0.19045，Chrome 159.0.8154.113、Edge 154.0.4258.37，无头隔离会话。CDP 返回单一自定义字体实排 6,177 个字形。每组检查 6 个码位与字形查找、页内选区和剪贴事件、键盘插入、无横向页面溢出、9 次可信的单字音频结束事件、试诵 MP3 播放与点字跳转。没有覆盖系统剪贴板内容。Pixel 7 和 iPhone 15 为 Chrome 仿真，未连接 Android 或 iOS 真机；原生输入法、系统剪贴板、扬声器、Safari 未验。真机应按同样六个码位另验，记录设备与系统版本、字体回退、跨应用复制和可闻结果。

[试诵直达链接](https://mangooding.github.io/tangut-voice/#poem)另经 Chrome 无参数访问，返回同一网页指纹。弹窗列出 34 个字次，MP3 实际播放至 14.270833 秒结束。

## P0-02 · 全库数据

[导入与差异](../docs/catalog.md)保留原读音、韵书候选行、来源与空值。韵书 27 行缺码和 3 行字码冲突隔离。公开李、三宅两栏非空并集 6,069 字，含存疑项。龚栏全库、韵书原表和逐项受限结果留在本地，公开计算程序、合规汇总和个例。未把龚勋当作龚煌城。

## P0-03 · 证据

[转录及反切复核](../docs/evidence.md)查得八处已见拼写与 West 表一致。八例反切中 𘚢 下字调类不同，另注「上」。掌中珠只复核位置，双向对音尚未判读。[亲属语线索及原图状态](../docs/comparative.md)记录“眼”的竞争假说及 1842 异读。原图尚待核，rgo / rgi 未决。没有独立材料保管人和已冻结的未见整组，盲测分母为 0，命中率未定义。

## P0-04 · 合成与声学

三档共 180 路，102 种不同 WAV。新增 20 份高降音复算一致，全部通过[预设音高和波形检查](../docs/acoustics.md)。上声候选复用 135 Hz 档。确认 F1/F2 估计随重合成有差异，不能据此确认音段准确。[起声时间](../docs/vot.md)复核两例弃权、一例随爆破点取法而变。历史调值、音位与语流均未证实。

## P0-05 · 试译与真人

从交接 MP3 的歌词标签[恢复四句及 34 字次](../docs/recitation.md)。提供者已确认可公开试诵及音色，原 MP3 已发布。GX202411 标签逐项比对无不一致，但不等于声学对齐。试译待审；合成参数不全，无法从头复刻旧音。未取得两位发音人的授权录音、独立盲听或真人对照结果。下一次采集须事先确定授权用途，分别录单字、词和整句，按 [PROTOCOL](../PROTOCOL.md) 留存原件及匿名编号。

## P0-06 · 公开与扩展

站点只打包 HTML、完整 WOFF2、经内容哈希去重的 102 份 WAV 和试诵 MP3，另提供单文件离线下载。李栏 MP3 合辑保留在仓库。多行候选在字页标记，未按同音或同形覆盖。16 项本地 Python 测试、Node 全部 180 路字节比对及 GitHub Pages 构建通过。在线自动化不接触 private/；依赖本地材料或 Praat 的检查须在本地复算。未满足全库音段核验与受限数据发布条件，未批量制造其余字头的样音。
