"""A small, synthetic identity and calibration audit for chapter 35."""
from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Trial:
    key: int
    agent: str
    body: str
    floor: str
    kg: int
    actor: str
    success: bool


def audit(rows, agent, body, kg=5, seed=35):
    unique = {}
    for row in rows:
        if row.key in unique and row != unique[row.key]:
            raise ValueError("conflicting trial")
        unique[row.key] = row
    groups = {}
    for row in unique.values():
        if (row.agent, row.body, row.kg, row.actor) == (agent, body, kg, agent):
            groups.setdefault(row.floor, []).append(row)
    rng = Random(seed)
    result = {}
    for site in sorted(groups):
        group = sorted(groups[site], key=lambda row: row.key)
        if len(group) < 4:
            result[site] = None
            continue
        rng.shuffle(group)
        n = len(group) // 2
        hold = group[:n]
        train = group[n:]
        selected = [row for row in train if row.success]  # intentionally biased
        rate = lambda xs: sum(row.success for row in xs) / len(xs) if xs else None
        result[site] = (rate(selected), rate(hold), len(selected), n)
    return result


class Hysteresis:
    def __init__(self, on=.8, off=.5, blocks=2):
        if not 0 <= off < on <= 1 or type(blocks) is not int or blocks < 1:
            raise ValueError("bad gate")
        self.on, self.off, self.blocks = on, off, blocks
        self.active, self.streak, self.last = False, 0, -1

    def update(self, block, score):
        if type(block) is not int or block <= self.last:
            raise ValueError("out of order or reused block")
        if score is not None and not 0 <= score <= 1:
            raise ValueError("bad score")
        if block != self.last + 1:
            self.streak = 0
        self.last = block
        crosses = score is not None and (
            score < self.off if self.active else score > self.on)
        self.streak = self.streak + 1 if crosses else 0
        if self.streak >= self.blocks:
            self.active = not self.active
            self.streak = 0
        return self.active


def trials():
    return [Trial(100 * i + j, "A", "old", site, 5, "A", j < wins)
            for i, (site, wins) in enumerate([("dry", 18), ("wet", 8)])
            for j in range(20)]


if __name__ == "__main__":
    for body in ("old", "new"):
        print(body, audit(trials(), "A", body))
    gate = Hysteresis()
    print([int(gate.update(i, x)) for i, x in enumerate([.9, .85, .6, .3, .5, .4, .2])])
