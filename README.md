# 智能动力学与 AgentOS · ElegantBook 2.6 研究稿

基线为 [xuenhappy/agentos 的 bd6c59b](https://github.com/xuenhappy/agentos/tree/bd6c59b4c395eee6f428f688555c1c74c62a8c3c)。本目录既可单独使用，也可放在原仓库的 v2 子目录。基线的 main.tex 保持不变。新稿从本目录的 main.tex 构建。

**本书按认识论、原理论、工程篇与衍生工程编排。全书 28 篇、189 章、391 节。第 49A 章接在第 49 章之后，保留后续章号。书前目录和正文书签列到章。附录 A–Y 含六组跨章实验。单独正文与合订本共用章号和图号。工程内的行段索引可用于复核原稿中的公式、案例和证明。技术附录之后保留参考文献，并附可回到正文的专题索引。**

正文按书中问题重写，保留或重绘旧矢量图，保留原书参考文献、两份 Lean 形式化源文件和编辑目录。原目录外的双轴治理候选章 042a 在附录 C 单列为补充研究。

| 阅读入口 | 用途 |
|---|---|
| [逐章推导、算法与案例复核](notes/rigor.md) | 189 章、25 组附录的复核依据、反例与修正。四部分用同一项湿滑判断说明 CSO 的实现、资源取舍和现实复核 |
| [2.6 版陈列公式对照](notes/equation-review-26.json) | 每项保留原式、修订式与修改理由，包括符号和标点变化 |
| [独立数值复算](audits/run.py) | 七组有限模型、推导边界、穷举与反例，可独立于生产原型核验 |
| [篇首语与全书目录](notes/reading.md) | 28 段篇首语、各章目标、合订本正文起页 |
| [2.5 版原稿对读与补写](notes/restoration.md) | 2.5 版逐章列出原稿位置、缺口、推导与案例的修订内容，另列前言、附录和文献 |
| [2.4 版逐章审读记录](notes/editorial-review.md) | 189 章、25 组附录与 6 项跨章实验的具体问题、改动小节数和改写理由，另列[陈列公式对照](notes/equation-review.json) |
| [逐章衔接复核](notes/continuity.md) | 2.6 版从第 48–50 章的配送车案例进入，按合订本页码对读 189 章各自相邻的两段论证 |
| [前言](preface.tex) | 原稿两张地图、四个检验问题与致读者。[理论总图](front-map.tex) 为可编辑的矢量图 |
| [CSO 学习与软件工程](chapters/126.tex) | 第 126 章讨论软件对象、操作契约、技能编译与自指学习。第 [127 章](chapters/127.tex) 检验边界，第 [98 章](chapters/098.tex) 以工单为例 |
| [书末专题索引](concordance.tex) | 从原书 142 份文稿的 2,460 段论述反查 2,386 个新版小节。原稿位置可跳转至固定版本 |
| [长稿定位表](notes/long-index.md) | 按原书行段查询重写后的小节、独立长稿和合订稿页码 |
| [四册页码](notes/parts.md) | 分册、正文单册和合订本的章首页对照 |
| [附录对照](notes/appendix-index.md) | 原附录 101 个节的起行，以及附录 A–Y 各小节的实排页码 |
| [原文复查表](notes/review.md) | [TSV](notes/review.tsv) 含公式、证明和案例的候选行号、原版本直达链接及新版承接范围 |
| [跨章实验](appendix/clab.tex) | 附录 C 的双轴治理，附录 D 的[报告发布](appendix/dlab.tex)，附录 H 的[工作区恢复](appendix/hlab.tex) |
| [救援机械狗](appendix/llab.tex) | 附录 L 的群体补位，附录 P 的[跨月回放](appendix/plab.tex)，附录 W 的[NPC 协议](appendix/wlab.tex) |
| [前沿试验](frontier.py) | 第 1、2 章的策略表、配对评估、变化来源与阈值 |
| [时序核算](timing.py) | 第 3、4 章的关键路径、最小割、带宽、重试与平均窗 |
| [限期授权](envelope.py) | 第 5 章的单进程许可、预留、撤销与重放 |
| [多尺度回路](spectrum.py) | 第 6、7 章的误差传播、自治边界、复核与提交、三维行动轨迹 |
| [集中度与拓扑可塑度](organization.py) | 第 8 章归一化熵、组织图差异、经验对照和结构迟滞 |
| [智能空间与规约](compare.py) | 第 9、10 章的重标、路径代价、最短区分输入与双向模拟 |
| [有效性](validity_witness.py) | 第 13 章条件有效性与观察缺口 |
| [投影与容量](door_fibers.py) | 第 18 章状态投影见证，另见 [第 39 章](wm_capacity.py) 的工作图接纳条件 |
| [固定拓扑](stable_ports.py) | 第 27–30 章另有 [提交权](one_writer.py)、[信号与信用](signal_credit.py)、[混合演化](hybrid_governance.py) |
| [第 49A 章](depth/fwlt49a.tex) | 从通用读图能力推到静态 LoRA 与 TCE 内的逐轮导航。含 32 个编号公式、21 幅矢量图和[实验记录与交接案例](examples/fwlt49a/README.md) |
| [FWLT 帧](fwlt_frame.py) | 第 48–51 章另有 [事件与输出](fwlt_events.py)、[有限预算](fwlt_budget.py)、[结果归因](fwlt_credit.py) |
| [控制工程算例](recover_sets.py) | 第 158、159 章的延迟、补证、迟滞、有限步恢复策略与不可行反例 |
| [观察器复验](observer_audit.py) | 第 160 章的分组校准、干预后果和未观测结果的上下界 |
| [程序与测试](notes/experiments.md) | 全部可复验模块与配套测试，按实际脚本列出 |
| [章节索引](contents.md) | 按新章号跳转到每个 TeX 文件 |
| [章级大纲](outline.md) | 按部分、篇、章阅读全书目标。含节级线索的[编校对照表](notes/editorial-outline.md)仅供核稿 |
| [流程图复核](notes/flow-review.md) | 框内余量、箭头间距、图号与印刷页码，含成书复核命令 |
| [原图复核](png-audit.md) | 全部 45 个 PNG、48 处引用、5 张未使用图及 46 个重绘位置 |
| [主题索引](notes/units.tsv) | 1,963 个源路径的章号和行号。路径有去向仅说明编排有覆盖，不能据此认定细节已写完 |
| [原图迁移](notes/migration.tsv) | 按原图环境追踪最终节号。figures.tsv 是按原始标题位置计算的初始落点 |
| [图关系定义](notes/graphs.json) | N 为每章新绘，R 为原位或移位替换。分号分支，右尖括号表示有向关系 |
| [算法示例](kernel.py) | 纯 Python，不连接真实设备，不依赖模型权重 |
| [台阶对照](stairs.py) | 40 条确定性反事实记录，检验地点、表面与机身版本三种解释 |
| [验证与限制](notes/validation.md) | 算法边界、实验结果与正式长稿验收条件 |

## 版式与插图

项目使用 [ElegantBook](https://github.com/ElegantLaTeX/ElegantBook) 4.7。随附的 elegantbook.cls 保持上游原文件，Git 文件对象标识为 ad8bb9ce1d0669c8846cc90708901b823aedb72e，许可说明见类文件。style.tex 选用原生中文章、节、引言、命题、定理、证明、示例框与书目格式，另外定义篇级入口和定制封面。封面沿用山谷水面的油画风格。青绿色主周期、金色中周期与朱红色小周期沿着彼此的轨迹展开。

书前目录用正文字重，部分另页起排，篇名缩进 15 磅，章号缩进 33 磅。章题用 9.4 磅，页码单列右对齐。各分册沿用相同的篇章层级。正文版芯、字号及行距沿用 2.4 版。

前言以原稿叙述为底，保留两张地图的论证顺序与原理论总图的主旨。补充的四部分路径图另置于《致读者》。关系图以 Graphviz 计算布局，按箭头与圆角边框的局部距离缩短曲线，再由 Inkscape 输出矢量图。其余图主要使用 TikZ。逐章图数下限取上一版 188 章长稿的实排计数。

## 构建与测试

进入本目录。建议使用 GNU Make、Python 3.10 以上、Graphviz（dot 支持 Pango 与 SVG）、Inkscape 1.x、Poppler 的 pdfinfo 与 pdftotext。中文使用 Noto Serif CJK SC、Noto Sans CJK SC、Noto Sans Mono CJK SC，等宽西文使用 DejaVu Sans Mono。TeX Live 需包含 XeLaTeX、xdvipdfmx、CTeX、xeCJK、TeX Gyre、newtx、TikZ、adjustbox、needspace、placeins、caption、biblatex、BibTeX 与 ElegantBook 依赖。基础试验使用标准库，张量试验另需 PyTorch。

~~~sh
make test
make pdf
make check
~~~

合订本位于 build/AgentOS.pdf。一次构建合订本、正文单册、四册和全部页码索引可直接用 make release。单独使用 make fwlt 可直接编译第 49A 章，输出 build/fwlt.pdf。独立目标 make excerpt 生成 build/first.pdf，make epistemology 生成 build/epistemology.pdf，make parts 生成 build/part2.pdf、build/part3.pdf 和 build/part4.pdf。make indexes 用六份编译结果刷新索引。书末专题索引以小节标签定位，生成时无须联网。build 仅含可再生文件。

单独核对数学和案例时，在根目录执行 `python3 audits/run.py`。七组复验均在单独的解释器中运行，只使用标准库。`make test` 还会运行原型测试和第 49A 章的实验复核。可选张量测试需要 PyTorch。第 18 章逐项说明 Lean 源码声明与未覆盖范围，当前版本未进行 Lean 编译。

完整构建后可另装 PyMuPDF，运行 [`python3 tools/compare_editions.py`](tools/compare_editions.py)。以正文单册为基准，逐章核对四个分册和合订本的章序与可提取文字。比较时去除页眉、页脚和空白，按 Unicode NFKC 规范化字形。篇首语、导读、附录及图形布局另行检查。

## 编辑和复核

2.6 版以 2.5 版为修订起点，保留章号与篇章顺序，第 49A 章新增五图，章内后续图号顺延。正文沿问题、必要条件、推导、反例与实验重新组织。第 49A 章用追责单与绕行单区分世界结构的表达和按任务解题的能力，再从任务间的折中算到同一任务内的改向。在 TCE 内部，带参数读出头的 JEPA 同时读取 SPC 观测、AHC 背景、目标和可见条件，逐轮生成低秩增量和温度。工作循环在同一个语言底座上展开。可从[两条边上的一次改向](examples/fwlt49a/navigation.py)与[同一轮的输入快照](examples/fwlt49a/snapshot.py)分别检查参数生成与情景交接。单步预测、滚动外推、动作净收益和清空工作区后的接续各有检验。

- 有 2.5 版 Git 提交 `7cbf348` 的本地仓库可在合订本完成排版后执行 `python3 tools/continuity.py`，复核正文小节、标题、公式标记及绘图代码并刷新对读页码。仅下载源码压缩包也可直接阅读表格。另有原版 `bd6c59b` 的独立源码目录时，可用 `python3 tools/evidence.py 原版目录` 重建原文复查表。

- chapters 保存数字编号的 188 章，depth/fwlt49a.tex 保存第 49A 章，depth 还保存部分独立算法段，includes.tex 保存分篇结构和篇首语。同步修改 notes/introductions.json 可保持目录与合订本一致。分册入口由 tools/edition.py 自动生成。章目标存放于 notes/editorial-outline.md，重建索引时自动更新 outline.md 与 notes/reading.md。
- cards.tex 按原序引入 appendix 中 25 篇附录和 6 组跨章实验。guides 为四部分导读。正文直接交代试验输入、步骤、结果、边界条件和反例。实现清单、运行环境及试验入口独立放在 notes/experiments.md 和 notes/validation.md。
- 每章的段落对应关系放在 notes/segments，前八章沿用 notes/long-source.tsv。notes/original-topics.json 保存旧章标题和原文候选行号。tools/concordance.py 合并上述信息并从当前章稿提取小节标题。源仓库保留于上级目录时，还可用 tools/base_audit.py 和 tools/evidence.py 复查标题、原图、推证和案例。
- 验收范围、页数基线和局限见 [验证记录](notes/validation.md)。两份 Lean 文件保留原形式化范围，本轮未执行 Lean 编译。题目和行段可定位，不能据此断言每个推导及图内参数均等价。
