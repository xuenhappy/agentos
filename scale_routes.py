"""Allocation after hard admission, and a hysteretic local-to-global gate."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Offer:
    event: str
    cost: int
    utility: int


def select(offers, capacity):
    if type(capacity) is not int or capacity < 0:
        raise ValueError("capacity")
    ordered = sorted(offers, key=lambda x: x.event)
    if len({o.event for o in ordered}) != len(ordered):
        raise ValueError("duplicate event")
    dp = [0] * (capacity + 1)
    history = []
    for o in ordered:
        if type(o.cost) is not int or o.cost <= 0 or type(o.utility) is not int:
            raise ValueError("integer cost and utility")
        used = bytearray(capacity + 1)
        for k in range(capacity, o.cost-1, -1):
            value = dp[k-o.cost] + o.utility
            if value > dp[k]:
                dp[k] = value
                used[k] = 1
        history.append(used)
    k, choice = capacity, []
    for o, used in zip(reversed(ordered), reversed(history)):
        if used[k]:
            choice.append(o.event)
            k -= o.cost
    return dp[capacity], tuple(reversed(choice))


@dataclass
class Gate:
    upper: int = 6
    lower: int = 3
    active: bool = False
    high: int = 0
    low: int = 0

    def update(self, residual, emergency=False):
        if emergency:
            self.active, self.high, self.low = True, 0, 0
            return "protect"
        if residual is None:
            self.high = self.low = 0
            return "unknown"
        self.high = self.high + 1 if residual >= self.upper else 0
        self.low = self.low + 1 if residual <= self.lower else 0
        if not self.active and self.high >= 2:
            self.active = True
            return "open"
        if self.active and self.low >= 3:
            self.active = False
            return "close"
        return "global" if self.active else "local"


DATA = [2, 6, 5, 6, 7, 5, 6, 3, 2, 3, 2, 8, 2]
ITEMS = [Offer("a", 4, 9), Offer("b", 3, 6), Offer("c", 3, 6)]

if __name__ == "__main__":
    g = Gate()
    print(select(ITEMS, 6))
    print([g.update(x) for x in DATA])
    naive = [False] + [x >= 6 for x in DATA]
    print("threshold switches", sum(a != b for a, b in zip(naive, naive[1:])))
