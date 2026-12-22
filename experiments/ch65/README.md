# AgentOS 第 65 章 · 事件凝结与液态情景记忆

本目录对应[第 65 章《液态情景记忆中的粒子生成与条件恢复》](../../chapters/ch_principle_048fa.tex)。包含五个独立种子的训练权重、留出测试、逐世界结果及连续留存模拟。全程使用 CPU，无需外部数据或模型服务。

## 实验问了什么

工作侧观察 36 帧连续语义流，每帧 6 行，每行 48 维。五个对象构成六条共用端点、可反向的 CSO 关系，物理行每帧打乱。凝结核从连续观察产生带符号的变化提议。其训练目标由带噪观测的前后差异构成，训练时允许看后三帧，实际发射只用截至下一帧的信息。情景侧只接收有限事件包，每个粒子有独立循环状态。恢复时无权访问原工作区。以新条件上的独立测验评价从已发射的证据学得的结构，再把结果归因给工作侧选出的反馈组合。

实验已提供角色坐标、首帧关系集合与三个语义通道。它检验了跨槽跟踪与自主选择时刻、方向和关系的能力。开放世界的对象发现、原始视频编码、端到端 FWLT 训练、任意粒度生成、跨会话无标识续接仍未验证。来源是否可靠在实验世界中人为控制。结构检验需要独立结果信号。

## 先检查已训练模型

实测环境为 Linux x86_64、Python 3.12.16、PyTorch 2.16.0+cpu、NumPy 2.3.5。每个训练进程只用一个计算线程。从仓库根目录进入实验目录，在独立环境中安装依赖。

```bash
cd experiments/ch65
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu
python3 -m pip install -r requirements.txt
python3 checks.py
python3 demo.py
python3 check_tables.py
```

16 项回归测试覆盖逐帧与批量一致、未来隔离、身份换位、工作区释放、空输入、去重乱序与过期、容量保护、反事实重建和两种梯度核验等。演示会打印每项事件的所指帧与可用帧、释放工作区之后的三项预测，以及不同策略在同一批候选中选中的两条反馈。演示只是单个样本。

## 从头训练

输出目录须为新目录，避免覆盖发布的权重和结果。先运行一次单种子完整实验，再按需运行全部五个种子。

```bash
python3 reproduce.py --seeds 11 --output rerun11
python3 verify_run.py rerun11 11
python3 reproduce.py --jobs 2 --output rerun5
python3 verify_run.py rerun5 11 23 37 53 71
```

每个种子在独立进程中按阶段执行。默认种子为 11、23、37、53、71。日志保存在新目录的 logs 下，出错时会指出相应日志。含种子 11 时同时进行测试和计时，包含五个预定种子时自动重建统计。比较程序要求 JSON 数据、NPZ 数组和参数张量逐值相等，忽略设备计时与序列化容器差异。本次已从零复跑全部五个种子，75 份 JSON、65 份 NPZ 和 20 份权重逐值相符。不同 CPU 指令集、后端或版本可能产生浮点差异。计时仅供本机参考。

## 对照正文阅读

| 章内位置 | 重点 | 结果或权重 |
|---|---|---|
| 65.3–65.4 | 有向端点对齐、快慢证据及静默误发 | detector.pt、mixed.pt、scores.json、stress.json |
| 65.5–65.9 | 接收、续接、循环状态、部分线索与关联传播 | reader.pt、graph.json、confirm.json |
| 65.10–65.12 | 细节蒸发、容量调度、训练与耗时 | life.json、各阶段训练曲线、bench.json |
| 65.13 | 结构沉降、发射选择、受限策略与可靠性反转 | policies.pt、credit.json、guard.json、paired.json |
| 65.14 | 直接恢复与结构补全的分项计数 | life.json、measurements.csv |

每个种子的四份 PyTorch 文件均为参数字典。detector.pt 与 mixed.pt 分别是凝结器首版与混合训练版，reader.pt 供两版共用。policies.pt 以 recall、shuffled、joint、strong 和 readapt 为键保存五种选择策略。可从 [demo.py](demo.py) 查看逐帧推理和载入方式。

## 怎样核对各项结论

| 任务 | 代码 | 明细 |
|---|---|---|
| 语义流、因果对齐、软目标、门控循环单元 | stream.py、fit_events.py、fit_slow.py | event_loss、mixed_loss、detector.pt、mixed.pt |
| 有界传输、绑定、共享恢复器与独立状态 | online.py、liquid.py、fit_reader.py | reader_loss、reader.pt |
| 严格与容差时刻、部分线索及消融 | evaluate.py、graph.py | scores、trace_*、graph |
| 静默、乱序、单类变化和有条件确认 | stress.py、confirm.py | stress、confirm |
| 等量反馈竞争、结构沉降、反事实归因、反转与再学习 | credit.py、guard.py | credit、guard、policy_loss、policies.pt、heldout_*、reversed_* |
| 细节损耗、承诺核查、容量竞争和时限 | river.py | life |
| CPU 计时、五种子汇总、分层配对重抽样 | benchmark.py、summarize.py | bench.json、summary.json、measurements.csv、paired.json |

明细在 runs/种子号 目录中。未注明后缀的轨迹与指标使用 JSON，逐世界数组使用 NPZ。根目录 measurements.csv 含均值、样本标准差以及五个种子的各自结果。执行 `python3 summarize.py` 会从这些明细重建统计，不重新训练。执行 `python3 check_tables.py` 核对正文六张实验结果表及汇总值。也可用 `python3 check_tables.py rerun5` 对照复跑目录。训练与测试的随机数流使用种子和阶段编号分开生成。测试中的真实身份、变化时刻与符号只供评分或构造指定的测试查询，模型拿不到真实对象编号。数据生成时的隐含规律仅用于生成反馈与独立检验答案。

### 读数时的四个区别

1. 事件 F1 的分母包含截断前的所有提议。每段最多交付 32 项。严格命中须同时匹配关系、时刻、分量和符号。常规条件共 3,840 段流、69,120 个真实事件。混合模型严格 F1 为 0.9593，直接作差为 0.7657。三帧渐变按起点、中点、中点正负两帧计算分别约为 0.156、0.691 和 0.938。
2. 只给起点与两个局部坐标，三个符号全对率 95.81%。只给起点降到 54.88%。图传播实验只用三条有后继的关系，分母不同。错误历史与清空循环状态是两种不同的消融。
3. 在结构实验中，每段最多选择两条反馈，其余通路不超过 30 项。门控器有五个可学习参数，只能使用来源和任务优先级。对 12 段流实际交出的反馈做一次线性结构更新，计分使用独立的新条件。阈值策略从 96 个验证世界中选择插值系数，测试集每种子 160 个世界。恢复得分是按查询频率加权的正确符号概率。仅恢复、错配、联合、受限四组的新条件准确率分别为 69.86%、69.75%、78.75%、75.58%。在来源反转测试里，old_family_share 始终指原来的来源类别。受限策略可由 guard.json 的 alpha 和 policies.pt 的 recall、joint 权重线性重建。
4. 连续留存实验重新使用普通事件额度，给定会话范围。每段建立至多八个粒子，每世界 64 个慢周期，保留上限 16 周期。72 个单位是抽象容量。到期核查衡量受保护的身份是否还在。direct_exact 是保有循环状态时三项答对，inferred_exact 含结构补全，absent 包含缺失和拒答。十周期时三者依次为 16.21%、22.96%、57.98%，剩余为误答。结构推断不能补签事实凭据。
