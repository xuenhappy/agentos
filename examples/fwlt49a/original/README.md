# FWLT 推导与小模型复现实验

主文为《基于知识结构生成与认知动力学预测协同的有限工作空间循环变换原理》。运行只需要本地 CPU 与 PyTorch，不依赖语料库、模型下载或 API。随包结果在 CPython 3.12.16、PyTorch 2.6.0+cpu、Linux x86_64 上生成。解压后进入含有 run.py 的目录。

```bash
python laws.py
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python run.py
```

第一步仅用标准库。已有依赖可略去安装。第三步从头训练三个种子并在工作目录的 results/ 下重新生成 18 份 CSV 和 summary.json，原始参考结果位于脚本目录。重复运行会覆盖 results/ 下的同名复算文件。如需保留每轮记录，请从新的工作目录向脚本传入绝对路径。若只想复核原始记录的均值和梯度，请在副本中执行 python verify.py，它会重新生成脚本当前目录内的 summary.json。

| 文件 | 实验含义 |
|---|---|
| derivation.md、laws.py | 初始推导、有限反例和枚举 |
| toy.py，film、token、none 三组 | 不同来源通道；warm 为预热，ar 为继续顺序训练，mix 为混合损失 |
| followup.py，fair 组 | 调整为同样的网络调用次数。order 是仅顺序分支，alternating 是交替分支 |
| dynamics.py，dynamics 组 | 从 followup 重训得到的冻结内核按相同动作递推，练习预测未来草稿 |
| control 组 | toy 内先导模型的效用查表实验，与 dynamics 独立 |
| verify.py、summary.json | 四个坐标梯度检查和跨种子聚合 |
| SHA256SUMS.txt | 包内其余文件清单，Linux 可用 sha256sum -c SHA256SUMS.txt 核对 |

每份 CSV 的数字后缀是种子。主查表任务按 4096 个准备计整对正确率。no_recall 只对要求召回的 2048 个准备计分。flip_conflict 保持原目标、反转动作，只评价两个来源内容不同的准备。reopen_first/second 已知错误位置并将其遮住，不能代表自主检错。exact_reverse 是对逆核解析求和，不是贪心值。

dynamics 的 h 是从共同起点出发的预测步数，relative 是同一时域下预测 MSE 除以复制起点的 MSE。blind_floor 是不看动作的理论下限。coverage 从四个真实阶段抽样，unroll 从共同起点展开四次。control 的 n 含三份正确提示、一份错误提示的加权枚举。oracle 为事后参考，不能部署。

本实验没有使用真实 LLM、完整 JEPA、文章级语义层次或真实机器人。不同版本和处理器可影响浮点逐字节复现。程序未附预训练权重，所有模型由有限数据即时训练。
