# 西夏语音研究交接 · 2026-12-30

[公开站点](https://mangooding.github.io/tangut-voice/) · [独立仓库](https://github.com/mangooding/tangut-voice) · [试听两栏](https://mangooding.github.io/tangut-voice/#U+17002)

## 第六轮 · 记号、介音、校勘和交叉配对

- [本轮核查](../docs/six.md)从原缺音表 154 个字开始，核完 [19 字 22 条转写](../reports/secondary-six.tsv)。新增 𗏍、𗬽、𘅦 三个无调试读，常规单字可听 6,026 / 6,177。[151 字余表](../reports/silent-six.tsv)含其他体系 16 字、残缺 63 字和空项 72 字。对照不计额外字头。
- [克劳森校勘](../docs/new-source6.md)定位 54 字 57 条，另复核英藏资料、《掌中珠》及韵书的位置。记号证据见[索氏](../docs/sofronov6.md)与[西田](../docs/nishida6.md)。尚未取得两套原字表全部图版。下一步先查 𘎅、𘎌 的义项，勿将同条、异体或误写当独立支持。
- [起音外推](../reports/transfer6.json)中 ŋ/d 与 ŋ/b 同样被判正，da 的 ə 组有缺测。不能据此确认第二音为 g。保留既有样音。[紧张度](../docs/tense6.md)的 6 个旧对照按同一时刻复核，3 对有反例。真人、真机及额外授权仍见[外部清单](../docs/pending.md)。
- [部署 7dd143c](https://github.com/mangooding/tangut-voice/actions/runs/52777190309)通过。59 项本地 Python 测试、浏览器脚本逻辑及正式构建均通过。内存不足时请顺序运行。网页按需加载 1,742 份 WAV。首页 920,959 字节，单文件离线页 61,920,935 字节，超过 GitHub 的 50 MiB 建议值。[匿名下载](../reports/browser-downloads.json)核首页、离线版和新增三字的 WAV，均为 HTTP 200 且与本地 SHA-256 一致。
- [离线](../reports/browser-local.json)和[线上](../reports/browser-https.json)均在 Chrome、Edge、Chrome 模拟的 Pixel 7 与 iPhone 15 验证完整字体，每种环境均有 6,177 个字形、50 次 WAV 自然播放结束、试诵播放，未发现水平溢出。第 27–29 次为随机 A/B/X，逐组核实 A、B 属于同一对且 X 时长与其中一个相符。其他位置的时长与离线同一配置一致。过往各轮浏览器原始报告保存在对应版本的 Git 历史。

## 第五轮 · 原书定位、气尾和起音复验

- [第五轮报告](../docs/fifth.md)。新增西田栏的 𘐃、𗴶，单字可听 6,023 / 6,177。[154 字待核](../reports/silent-fifth.tsv)含 19 个其他体系字、63 个原栏残缺字、72 个五栏均缺字。另有 𗃐“腰”义词位假说，仅供对照。旧版报告按相应提交查阅。
- 8 字 15 处书影有逐格定位，93 条未知等别的上标已按三宅 4.0 和作者凡例核调类。16 对 ŋ/g 的早段频谱方向均相符，m/b、n/d 也相符。未据此确认发音部位。真机、真人和原始资料再分发见[独立清单](../docs/pending.md)。
- 本地 49 项 Python 测试通过。Node 核验 6,023 字覆盖、1,618 份网页 WAV、13 个文献对照页和 44 题自测。离线构建改为逐条写入 WAV，避免将大段 ASCII 音频转为宽字符。重建后与正式离线页逐字节比较。
- [正式部署 d2bb03c](https://github.com/mangooding/tangut-voice/actions/runs/52765849199)通过。匿名下载[五项校验](../reports/browser-downloads.json)均为 HTTP 200，SHA-256 与本地相同。在线首页 892,816 字节，离线页 59,135,188 字节。GitHub 提醒单文件超过 50 MiB 建议值，网页端音频按需加载。
- [离线](../reports/browser-local.json)及[公开 HTTPS](../reports/browser-https.json)各用 Chrome、Edge 和桌面 Chrome 的 Pixel 7、iPhone 15 模拟视口测试。每项确认项目字体实际呈现 6,177 字、37 次 WAV 自然结束和试诵播放，复核 19A24 字位检索和入声标记。三宅部分资料来自原 HTTP 链接，已记录字节指纹和传输限制。未作真人听辨或独立历史命中统计。

## 第四轮 · 版本对照与自测

- [研究结果与复算](../docs/fourth.md)。字头可听 6,021 / 6,177，[156 字缺音](../reports/silent-fourth.tsv)。[三站复核](../docs/primary-followup.md)五张表分别同源，93 字恢复未知等别，包括缺音表的 65 字。12 字提供文献对照，其中 7 字可听版本、分写或参照波形。未以替字补读。丁本 73b 定位未过，6077 两版元音差异通过工程检验。
- [辨音自测](https://mangooding.github.io/tangut-voice/#abx)含 16 组 ŋ/g 和 6 组紧张标记，整音节中 19 组有稳定时长差。22 组均另提供 160 ms 片段，活动跨度差不超过 4 ms。未采集真人作答。新增 2 条版本音和 44 条等长片段，网页共 1,611 条去重 WAV。42 项本地 Python 测试和 Node 两档共 44 题通过。
- [部署 aac15b2](https://github.com/mangooding/tangut-voice/actions/runs/52239164751)通过。匿名获取首页 882,234 字节、离线包 58,868,926 字节、两版 6077 与一个等长 WAV，[五项均为 HTTP 200 且指纹一致](../reports/browser-downloads.json)。GitHub 提醒离线文件大于 50 MiB 建议值，线上首页按需加载。此次工作流仍有上游 Actions 的 Node 20 弃用提醒。
- [本地](../reports/browser-local.json)与[公开 HTTPS](../reports/browser-https.json)均经 Chrome、Edge 和桌面 Chrome 的 Pixel 7、iPhone 15 模拟视口验证，每种环境 6,177 个字形均用项目字体，32 次单字及实验播放自然结束，另验试诵。Chrome 离线直达 #abx 的额外导出检查选择紧张标记、等长片段，逐题播完 A、B、X 后均选无法分辨，导出六条记录的 match 均为空，三段播放次数各一。仅为程序模拟，未收集听者数据。
- 下一步按[路线图](../ROADMAP.md)核原条的同音、文海索引及原书。真机、真人和需许可的材料见[独立清单](../docs/pending.md)。历轮记录中的浏览器报告按各版的提交查看。

## 第三轮 · 补音与反例

- [171 字处置记录](../docs/recovery.md)已完成。先核 28 字 31 条其他体系原串，放行 7 字。原栏残缺的 63 字保留。五栏均缺的 80 字按 Unicode 18 来源号查核，8 字有可定位读法，全部保留出处、原标记和限定。全库 6,021 / 6,177 可听。[156 字待核表](../reports/silent-current.tsv)按分组保留原串与未放行原因。
- [ŋ/g](../docs/nasal.md)的瞬态方向未能跨环境稳定复现。de 在三元音的初试表现没有推广到 jow，保留原第 08 字。追加的时序线索在其他发音部位也出现。[紧张标记实验](../docs/tense.md)六对通过同码基线的相对操控门槛，保留 30 个负对照和跨音节反例。未采用绝对阈值判定历史音值，实验音不覆盖原库。
- 在线和离线播放器均有本轮补音、音段实验筛选。1,565 份去重后的 WAV 包含 1,543 种字头样音及实验页另载的 22 种音，仓库另存非网页探针。37 项本地 Python 测试通过。真机、人声、盲听及[待授权事项](../docs/pending.md)不计通过。下一轮优先校原书 6075–6077 的转写差异、同音组歧义及合写词边界。

- [最终部署 4186063](https://github.com/mangooding/tangut-voice/actions/runs/52016002517)通过，已将 U+187F0 的合写证据定位到 UTN 42 第 17 页。Node 逐一核验所有新增路径与 156 个缺音字。[匿名下载](../reports/browser-downloads.json)的首页 848,494 字节、离线版 58,330,858 字节和 ld、ku 实验、ŋ 起音三份 WAV 均为 HTTP 200，SHA-256 与构建一致。GitHub 提示离线包超过 50 MiB 建议值，在线首页按需加载。
- [线上](../reports/browser-https.json)及[离线](../reports/browser-local.json)各验 Chrome、Edge 和 Chrome 模拟的 Pixel 7、iPhone 15。每组实排 6,177 字，20 次可信播放结束事件。检查 U+173CC、U+18D1F 新音及来源、ku 与 ŋ/g 连听、U+18D20 及 U+187F0 的弃权状态和试诵 MP3 跳转。未发现整页横向溢出。部署组件提示 Node 20 弃用，构建和部署均成功。

## 第二轮 · 单字试听（存档）

- [冻结方案](../docs/segment-plan.md)在本地提交 a0e6565。15 项指定对立检查通过，9 个交换或复制对照均被拒绝，另列 4 对同码反例。旧第 08 字两段低频周期时间同为 75 ms，该指标无区分力。未做独立历史盲测。详见[实验与复算](../docs/expansion.md)。
- 逐批覆盖 125/128、998/1,024、6,001/6,177。修复 5 组控制码恢复李栏 109 个栏位，另有 2 组仍拒绝。补入 5 字其他体系读法，逐字列明来源。最终 6,006 字可听，1,542 份可播放 WAV 按内容去重。原 20 字保留三档，扩库 5,986 字采用统一音高。没有把三宅末数当调类。
- [剩余 171 字](../reports/silent.tsv)中 28 字先核其他体系，63 字校核残缺或疑标，80 字须找新来源。原始条目不推断、不覆盖。下一项先核 28 字的转写，重新设计第 08 字鼻音与塞音的可证伪测量。[设备、参与者及授权](../docs/pending.md)独立跟踪。
- [网页提交](https://github.com/mangooding/tangut-voice/commit/3fbf82c4ee20909588b2e03696029f1ad0dec14b)。24 项本地 Python 测试通过。Node 核对三档 180 条路径、扩库索引和所有扩库 WAV 字节。本机 [Chrome 与 Edge 离线验收](https://github.com/mangooding/tangut-voice/blob/b604552d733f1427f6b5cda4492901a073c4eebb/reports/browser-local.json)还包括两种手机模拟视口。单文件 57,654,056 字节，GitHub 提示超过建议大小，保留以便直接离线使用。网站首页单独构建，音频按需请求。

- [GitHub Pages 构建与部署](https://github.com/mangooding/tangut-voice/actions/runs/52011817718)均通过。[无参数匿名复验](https://github.com/mangooding/tangut-voice/blob/b604552d733f1427f6b5cda4492901a073c4eebb/reports/browser-downloads.json)覆盖首页 817,856 字节、离线版及 U+17002 两条和 U+17070 一条 WAV，全部返回 HTTP 200，与本地构建 SHA-256 一致。工作流中上游上传组件有 Node 20 弃用提示，本次运行成功。
- [线上浏览器验收](https://github.com/mangooding/tangut-voice/blob/b604552d733f1427f6b5cda4492901a073c4eebb/reports/browser-https.json)与本地使用同一组测试。Chrome 159、Edge 154 及 Chrome 模拟 Pixel 7、iPhone 15 均以完整自定义字体排出 6,177 字，未出现页面横向溢出。每组收到 12 次可信播放结束事件，含原样本三档、新增双栏及补充读法。U+18D20 无误放按钮。原 MP3 可播放并能从试诵跳到字页。未用此结果代表真机或实际听感。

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
