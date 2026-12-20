"""第 49A 章：有限表上的信息界、两步反向概率和控制代价，均用有理数计算。"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from random import Random

COST = F(3, 20)
VALUES = range(4)
BITS = range(2)


def split(seed=1209):
    """整组划分。代表按字典序排列，同一张表的四个异或平移不会跨集合。"""
    reps = [(0,) + tail for tail in product(VALUES, repeat=3)]
    Random(seed).shuffle(reps)

    def expand(group):
        return [tuple(v ^ k for v in row) for row in group for k in VALUES]

    return expand(reps[:48]), expand(reps[48:])


def encode(x, b):
    c, f = divmod(x, 2)
    return c, c ^ f ^ b


def samples(tables):
    for table in tables:
        for a, b, q, u in product(VALUES, BITS, VALUES, BITS):
            r = table[q]
            yield a, b, q, r, u, encode((a, r)[u], b)


def bayes_bounds(tables):
    """对剩余可见信息分组，逐组只猜人数最多的目标。"""
    blind_u, blind_r = defaultdict(Counter), defaultdict(Counter)
    for a, b, q, r, u, target in samples(tables):
        blind_u[a, b, q, r][target] += 1
        if u == 1:
            blind_r[a, b, q][target] += 1

    def best(bins):
        return F(sum(max(c.values()) for c in bins.values()),
                 sum(c.total() for c in bins.values()))

    return best(blind_u), best(blind_r)


def reveals(alpha_prev, alpha_now):
    """给定本级为掩码，前一级仍可见的后验概率。"""
    if not 0 <= alpha_now <= alpha_prev <= 1 or alpha_now == 1:
        raise ValueError("非法保留率，或给定掩码的事件概率为零")
    return F(alpha_prev - alpha_now, 1 - alpha_now)


def reverse_pair(p1, p2, p2_after_1, p1_after_2, middle=F(1, 2)):
    """逐一路径求和。任何先揭开的错误都是吸收失败，故只跟踪全对路径。"""
    if any(not 0 <= p <= 1 for p in (p1, p2, p2_after_1, p1_after_2)):
        raise ValueError("真实位概率越界")
    h = reveals(middle, 0)
    total = F(0)
    for first, second in product(BITS, repeat=2):
        path = (h if first else 1-h) * (h if second else 1-h)
        if first == second:  # 同在第一步揭开，或同在第二步揭开
            ok = p1 * p2
        elif first:
            ok = p1 * p2_after_1
        else:
            ok = p2 * p1_after_2
        total += path * ok
    return total


def outcomes(tables):
    """动作选择的解析对照。假设按所选来源精确编码，不调用学习内核。"""
    for a, b, _, r, u, target in samples(tables):
        success = tuple(int(encode(x, b) == target) for x in (a, r))
        # 3 份正确提示，1 份错误提示。权重用于求期望。
        for hint, weight in ((u, 3), (1-u, 1)):
            yield (a != r, hint), success, weight


def conditional_policy(train, cost=COST):
    counts = defaultdict(Counter)
    for key, success, weight in outcomes(train):
        counts[key]["n"] += weight
        for action in BITS:
            counts[key][action] += weight * success[action]
    # 预期净收益严格增加才选一，在平局处选零。
    return {key: int(F(c[1] - c[0], c["n"]) > cost) for key, c in counts.items()}


def decision_table(train, holdout, cost=COST):
    policy = conditional_policy(train, cost)
    scores = defaultdict(Counter)
    for (conflict, hint), success, weight in outcomes(holdout):
        actions = {
            "固定零": 0,
            "固定一": 1,
            "只按提示": hint,
            "条件频率": policy[conflict, hint],
            "解析规则": int(conflict and hint and cost < F(1, 2)),
            "事后上限": int(success[1] - success[0] > cost),
        }
        for name, action in actions.items():
            c = scores[name]
            c["ok"] += weight * success[action]
            c["use"] += weight * action
            c["n"] += weight
    return {name: (F(c["ok"], c["n"]), F(c["use"], c["n"]),
                   F(c["ok"] - cost * c["use"], c["n"]))
            for name, c in scores.items()}


def error_ratio(truth, pred, initial):
    """同一时域的准备及坐标已展平。先求和，再取比。"""
    if len(truth) != len(pred) or len(truth) != len(initial):
        raise ValueError("向量长度不一致")
    numerator = sum((a-b)**2 for a, b in zip(truth, pred))
    denominator = sum((a-b)**2 for a, b in zip(truth, initial))
    if denominator == 0:
        raise ValueError("复制基线没有误差，误差比未定义")
    return F(numerator, denominator)


def path_budget(gains, local_errors, start=0):
    """逐步计算 e[j+1] ≤ L[j] e[j] + ε[j] 的上界。"""
    bound = F(start)
    if bound < 0:
        raise ValueError("初值误差不能为负")
    trace = []
    for gain, eps in zip(gains, local_errors, strict=True):
        if gain < 0 or eps < 0:
            raise ValueError("上界不能为负")
        bound = gain * bound + eps
        trace.append(bound)
    return trace


def try_repair(snapshot, current, slot, value, valid):
    """演示已知待修位置的局部替换。版本相符且整对通过独立检查才接纳。"""
    version, pair = current
    if snapshot != version or slot not in BITS or value not in BITS:
        return current
    updated = tuple(value if i == slot else bit for i, bit in enumerate(pair))
    if updated == pair or not valid(updated):
        return current
    return version + 1, updated


def main():
    train, holdout = split()
    print("训练表、留出表、留出准备数", len(train), len(holdout),
          sum(1 for _ in samples(holdout)))
    print("隐藏来源、移除召回的整对上界", *bayes_bounds(holdout))
    print("策略      成功率   来源一比例   净收益")
    for name, (ok, use, net) in decision_table(train, holdout).items():
        print(name.ljust(6), f"{float(ok):.2%}", f"{float(use):.2%}", f"{float(net):.5f}")
    print("另设算例，非训练测量")
    print("四步累计误差界", *(str(e) for e in path_budget([2]*4, [F(1, 100)]*4)))
    print("反向路径成功率", reverse_pair(F(4, 5), F(3, 4), F(9, 10), F(2, 3)))
    print("接纳局部修订", try_repair(7, (7, (1, 1)), 1, 0, lambda y: y == (1, 0)))


if __name__ == "__main__":
    main()
