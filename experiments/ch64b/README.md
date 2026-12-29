# 第 64B 章的工作区与公共黑板观测

[第 64B 章](../../chapters/ch_principle_048f_workspace.tex)第 6 节的具身算例检验一个时间关系。SPC 检测到一项状态以后，报告可以已经占用证据区的物理地址，却仍未被公共读区采纳。

[输入输出时间曲线](../../images/fwlt_board/robot.png) · [全工作区热力图](../../images/fwlt_board/workspace.png) · [公共黑板热力图](../../images/fwlt_board/blackboard.png)

## 复现

在仓库根目录运行以下命令。数值计算只需 NumPy，绘图另需 Matplotlib 和中文字体。复核环境为 Python 3.12、NumPy 2.3.5、Matplotlib 3.10.8 和 Noto CJK。无需模型服务或外部数据。

```bash
python -m pip install -r experiments/ch64b/requirements.txt
python experiments/ch64b/simulate.py
python experiments/ch64b/simulate.py --dump build/ch64b
python experiments/ch64b/figures.py
```

第一条 Python 仿真命令执行主试验和两项对照，运行内置断言。带 `--dump` 时在指定目录输出 CSV 和约 140 MiB 的全精度压缩数组。最后一条命令从头计算并更新两份随书 CSV 和三张插图。可用 `--out build/ch64b/images` 指定另一个图片目录。不同字体和渲染库可能改变字形，比较数值时以原始通道为准。

## 从一个槽核对一项交付

| 轮次 | 物理地址 | 作用 | 幅度 A | 变化率 D | 传入 I | 送出 O |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 68 | 1022 | 报告已到，等待竞争 | 1.022546 | 40.901834 | 0 | 0 |
| 69 | 1022 | 原报告被采用 | 1.022546 | 0 | 0 | 1.022546 |
| 69 | 750 | 目的读槽接收报告 | 1.022546 | 40.901834 | 1.022546 | 0 |

这里按从零开始的物理地址编号。第 68 轮核心采用了来自第 715 行的旧版本，写入第 756 行。第 69 轮的第 750 行与该轮绑定的第 1022 行逐分量相等。只看发送方的净变化，会漏掉第二次交付。第 72 轮语音接口发出一次询问，第 90 轮外部应答到达，第 96 轮速度参考恢复。模拟器中的轮次标注是计算开始时刻，状态与实际速度记录在这轮提交之后。

- [trace.csv](trace.csv) 保存 192 轮传感器、速度、位置、核心胜出源和事件记录。右侧真实净宽为 `right_m`，测量值为 `depth_m`。无写入时 `winner` 为 −1。`waiting` 表示轮末是否仍有报告等待处理。`alarm`、`admitted`、`request` 是一次性事件。`answer` 与 `left_route` 为持续状态。
- [selected_board.csv](selected_board.csv) 保存 5 个时刻各 66 行的八个原始观测值。依次抽取物理地址 704 至 747、1022 至 1023、748 至 767。报告行只在全工作区的锚点处占用一次物理存储。
- `state.npz` 中的 `state` 是 192 × 1024 × 128 的轮末状态，`image` 为 192 × 1024 × 8 的观测，`board` 是 192 × 66 × 8 的黑板视图。`rows` 给出黑板到物理行的映射，`selected` 给出 26、44、68、69、112 五个轮次。

```python
import numpy as np

with np.load("build/ch64b/state.npz") as data:
    image, board, state = data["image"], data["board"], data["state"]
    np.testing.assert_array_equal(board, image[:, data["rows"]])
    np.testing.assert_array_equal(state[68, 756], state[67, 715])
    np.testing.assert_array_equal(state[69, 750], state[69, 1022])
    np.testing.assert_allclose(image[:, :, 2].sum(1), image[:, :, 3].sum(1))
```

## 计算口径

基础频率 40 Hz，深度测量 20 Hz，普通专家依各自周期更新。每轮先换入外部锚点，普通专家读取旧端口和旧公共状态，局部提交用刚更新的本区端口生成。核心用旧提议和本轮绑定的 SPC 报告竞争，每轮至多改写一个读槽。共享矩阵形状为 768 × 1024，槽宽取 128，矩阵和传感器噪声的随机种子分别为 6402、6403。

A、D、I、O、X、C、P、F 依次表示幅度、变化率、跨区传入、跨区送出、区内作用量、向量抵消比例、匀速外推偏差、刷新年龄。I 与 O 统计实际送出的向量幅度。普通提议与本区端口归入同一区间，故其写入记在 X 列。读槽收到的是单个胜出向量，C 在此为零。保留的旧值不重复计入交付。未使用的地址可以具有非零刷新年龄。色标按列用固定上限截断后取平方根，五幅图共用量程，CSV 则保留原量纲。

## 干预与解释范围

- 主试验模拟右侧通道受阻后的制动、反复扫视、报告竞争与询问。SPC 只读取扫视与里程估计所对应的低维观测。每次试验只允许同一事件产生一个根报告。
- `run(block_spc=True)` 保留报告绑定，单独关闭它在核心的获选资格。制动和检测仍出现，询问、许可和恢复运动没有发生。主试验与此对照在第 69 轮以前的观测相同。
- `run(slide=False)` 保持右侧净宽不变。相同随机数序列下未触发报告。

这是低维传感与纵向运动的合成闭环。扫视、通行条件、强化的视觉至运动通路、报告门限、询问模板和应答延迟均由程序规定。语音请求由已被核心采纳的报告触发，时机服从语音头时钟。程序没有模拟完整四足接触动力学、训练语义专家、验证真机安全或进行情景粒子训练。它能检验数据的交付次序及干预效果，不能据以断定模型具有主观体验或已经处在临界态。
