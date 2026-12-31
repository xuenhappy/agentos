#!/usr/bin/env python3
"""AgentOS 情景回放实验 | 上下文分组与未知二元关系的发现

依赖 Python 3.10+ 与 NumPy。用 python3 baseline.py 运行。
复现实验使用 Python 3.12.16、NumPy 2.3.5。可自定世界数量、种子、前序线索强度。
    python3 baseline.py --worlds 20 --seed 82103 --cues 0 0.15 0.25 0.55

这是合成的机制检验。没有使用真实 AgentOS 运行数据或脑科学实验数据。
学习器已知动作身份、通用观测通道和要预测的下一步二值结果。每个动作有稳定的身份。
学习器不知道动作属于哪个隐含情景类，也不知道哪两个通道的关系有效。
前序线索强度是从本类专属分布抽取前序符号的概率，剩余概率从所有符号中抽取。
每个动作的 96 条历史用于流式计数和维护 16 条均匀样本。
每次以一个动作作为线索，取另外四个动作的 64 条样本，生成临时情景群。
只靠这些片段提名候选，不把回放当作增加了真实试验次数。
未来 48 次新经历用于依次预测、计数、筛选。之后另取 64 次检验最终准确率。

表中指标先按各世界内 48 个动作平均，再跨世界取均值。
同类率 = 回放的邻居中，和目标动作共享隐藏生成规律的比例。
提名率 = 候选中包含真实信号对的比例。单变量模型没有二元提名。
选对率 = 筛选后保留下来的正好是真实信号对的比例。
准确率 = 对最后的独立数据预测下一步结果的正确比例。
标准差 = 不同世界之间准确率的总体标准差，以百分点表示。

近邻对比采用 Relief 的基本思路，参见 Urbanowicz 等人的综述
https://doi.org/10.1016/j.jbi.2018.07.014
合成器的信号对全集用于设置真值和随机抽签，方法只为 4 项获选配对维护计数。

限制
1. 合成条件特意采用独立、等概率的二值信号，令单变量边际信息为零。
2. 只有 48 个动作，因此可直接比较 48 个小型摘要。在大规模系统里仍需要有界索引。
3. 实验只检测预测关系，不识别因果。固定预算无法发现任意阶关系。
4. 这不是对人脑回放过程的生理模拟。真实系统还要处理信号缺测、漂移和来源相关。
"""
from __future__ import annotations

import argparse
import itertools
from collections import defaultdict
from math import lgamma
import numpy as np

D, FAMILIES, ACTIONS, CUES = 12, 6, 48, 24
HISTORY, KEEP, NEIGHBORS = 96, 16, 4
LEARN, TEST = 48, 64
PAIRS = list(itertools.combinations(range(D), 2))
METHODS = ("上下文分组与对比", "随机分组与对比", "仅统计单个信号", "随机提名四对")
NOISE = 0.05


def generate_world(seed, cue_strength):
    """仅模拟器使用隐含分组和关系。按来源分开历史、候选学习、最终测试。"""
    rng = np.random.default_rng(seed)
    family = rng.permutation(np.arange(ACTIONS) % FAMILIES)
    hidden = rng.choice(len(PAIRS), FAMILIES, replace=False)
    polarity = rng.integers(2, size=FAMILIES)
    a, b = np.array([PAIRS[j] for j in hidden[family]]).T

    def incoming(n):
        x = rng.integers(2, size=(ACTIONS, n, D), dtype=np.int8)
        rows = np.arange(ACTIONS)
        # 某一对信号的同异关系决定下一步，5% 的结果翻转。
        y = (x[rows, :, a] ^ x[rows, :, b] ^ polarity[family, None]
             ^ (rng.random((ACTIONS, n)) < NOISE)).astype(np.int8)
        return x, y

    prior = np.where(
        rng.random((ACTIONS, HISTORY)) < cue_strength,
        4 * family[:, None] + rng.integers(4, size=(ACTIONS, HISTORY)),
        rng.integers(CUES, size=(ACTIONS, HISTORY)),
    )
    prior = rng.permutation(CUES)[prior]
    history = incoming(HISTORY)
    # 保存抽样使用的随机数，保证不同方法面对相同的历史样本。
    slots = [rng.integers(t + 1, size=ACTIONS) for t in range(KEEP, HISTORY)]
    future = incoming(LEARN)
    test = incoming(TEST)
    truth = (family, hidden)
    return prior, history, slots, future, test, truth, rng


def summarize(prior, history, slots):
    """只有本动作的前序分布和定额样本会参与后面的回放。"""
    hx, hy = history
    hist = np.zeros((ACTIONS, CUES), dtype=float)
    x = hx[:, :KEEP].copy()
    y = hy[:, :KEEP].copy()
    for t in range(HISTORY):
        hist[np.arange(ACTIONS), prior[:, t]] += 1
        if t < KEEP:
            continue
        # 蓄水池抽样，单条经历的入样概率为 KEEP / (t + 1)。
        slot = slots[t - KEEP]
        rows = np.flatnonzero(slot < KEEP)
        x[rows, slot[rows]] = hx[rows, t]
        y[rows, slot[rows]] = hy[rows, t]
    hist /= np.linalg.norm(hist, axis=1, keepdims=True)
    return hist, x, y


def difference_scores(x, y):
    """对每条经历比较一个异结果近邻和一个同结果近邻。"""
    distance = (x[:, None, :] != x[None, :, :]).sum(axis=-1)
    same = y[:, None] == y[None, :]
    if same.all() or (same.sum(axis=1) < 2).any():
        return np.zeros(D)
    forbidden = np.eye(len(x), dtype=bool)
    miss = np.argmin(distance + same * (D + 1), axis=1)
    hit = np.argmin(distance + (~same | forbidden) * (D + 1), axis=1)
    return (x != x[miss]).mean(0) - (x != x[hit]).mean(0)


def propose(x, y, jitter, order):
    """只为三个提名信号的三种配对及一项探索配对分配增量计数。"""
    top = np.argsort(-(difference_scores(x, y) + jitter))[:3]
    candidates = list(itertools.combinations(sorted(top), 2))
    candidates.append(next(PAIRS[i] for i in order if PAIRS[i] not in candidates))
    return candidates


def fit(candidates, x, y):
    """用后续新经历逐次比较候选和无条件基线，返回冻结的预测表。"""
    powers = 2 ** np.arange(len(candidates[0]))
    keys = x[:, np.array(candidates)] @ powers
    n = len(candidates)
    total = np.zeros((n, 2 ** len(powers)), dtype=int)
    positive = np.zeros_like(total)
    scores = np.zeros(n)
    rows = np.arange(n)
    for k, outcome in zip(keys, y):
        # 每次都先预测后观察，Beta(1, 1) 平滑。
        pred = (positive[rows, k] + 1) / (total[rows, k] + 2)
        scores += np.log(np.where(outcome, pred, 1 - pred))
        total[rows, k] += 1
        positive[rows, k] += outcome
    successes = int(y.sum())
    # 用同一平滑模型的无条件累积对数预测概率作基线。
    baseline = lgamma(1 + successes) + lgamma(1 + len(y) - successes) - lgamma(len(y) + 2)
    best = int(np.argmax(scores))
    # log(n) 是这里采用的候选数量惩罚，不代表统计显著性检验。
    if scores[best] <= baseline + np.log(n):
        return None, (successes + 1) / (len(y) + 2)
    return candidates[best], (positive[best] + 1) / (total[best] + 2)


def accuracy(model, x, y):
    selected, table = model
    if selected is None:
        prediction = table >= 0.5
    else:
        keys = x[:, selected] @ (2 ** np.arange(len(selected)))
        prediction = table[keys] >= 0.5
    return (prediction == y).mean()


def run_world(seed, cue_strength):
    prior, history, slots, future, test, truth, rng = generate_world(seed, cue_strength)
    hist, x, y = summarize(prior, history, slots)
    del prior, history, slots
    similarity = hist @ hist.T
    np.fill_diagonal(similarity, -np.inf)
    results = defaultdict(list)
    for action in range(ACTIONS):
        # 临时分组只看前序分布。隐藏类别和本轮结果都不参加寻址。
        near = np.argsort(-similarity[action])[:NEIGHBORS]
        random_group = rng.choice(np.delete(np.arange(ACTIONS), action), size=NEIGHBORS, replace=False)
        order = rng.permutation(len(PAIRS))
        jitter = rng.random(D) * 1e-8
        local = propose(x[near].reshape(-1, D), y[near].ravel(), jitter, order)
        shuffled = propose(x[random_group].reshape(-1, D), y[random_group].ravel(), jitter, order)
        candidates = (local, shuffled, [(z,) for z in range(D)], [PAIRS[k] for k in order[:4]])
        for i, cand in enumerate(candidates):
            model = fit(cand, future[0][action], future[1][action])
            score = accuracy(model, test[0][action], test[1][action])
            # 评估阶段才核对隐含真值。
            family, hidden = truth
            target = PAIRS[hidden[family[action]]]
            ids = random_group if i == 1 else near
            purity = (family[ids] == family[action]).mean() if i < 2 else np.nan
            results[METHODS[i]].append((purity, target in cand, model[0] == target, score))
    return {method: np.mean(rows, axis=0) for method, rows in results.items()}


def main():
    p = argparse.ArgumentParser(description="情景回放合成实验。所有方法共用相同的独立测试数据。")
    p.add_argument("--worlds", type=int, default=20)
    p.add_argument("--seed", type=int, default=82103)
    p.add_argument("--cues", nargs="+", type=float, default=[0, 0.15, 0.25, 0.55])
    args = p.parse_args()
    if args.worlds < 1 or args.seed < 0 or any(not 0 <= c <= 1 for c in args.cues):
        p.error("世界数必须为正数，种子必须非负，线索强度须在 [0,1] 内。")
    print(f"世界数 {args.worlds}，每个世界 {ACTIONS} 个动作，{HISTORY} 条历史/动作。")
    print(f"每个目标回放 {KEEP * NEIGHBORS} 条，另用 {LEARN} 条新经历统计和筛选，{TEST} 条独立测试。")
    print("线索强度\t方法\t同类率\t提名率\t选对率\t准确率\t标准差(百分点)")
    for cue in args.cues:
        rows = [run_world(args.seed + j, cue) for j in range(args.worlds)]
        for i, method in enumerate(METHODS):
            vals = np.array([r[method] for r in rows])
            avg = vals.mean(axis=0)
            fields = [f"{val:.2%}" if np.isfinite(val) else "—" for val in avg]
            if i == 2:
                fields[1:3] = ["—", "—"]
            print(f"{cue:.2f}\t{method}\t" + "\t".join(fields) + f"\t{100*vals[:, 3].std():.2f}", flush=True)


if __name__ == "__main__":
    main()
