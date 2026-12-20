"""Partial order of sampled events and a deadline-limited search. Integer ticks."""
from collections import defaultdict
from dataclasses import dataclass
from graphlib import TopologicalSorter


@dataclass(frozen=True)
class Sample:
    key: str
    source: str  # device and boot session
    seq: int
    lo: int
    hi: int
    received: int
    after: tuple = ()


def view(samples, now):
    data, series = {}, defaultdict(list)
    for s in samples:
        if s.received > now:
            continue
        if s.key in data:
            if data[s.key] != s:
                raise ValueError("conflicting sample")
            continue
        if s.lo > min(s.hi, s.received):
            raise ValueError("bad clock interval")
        data[s.key] = s
        series[s.source].append(s)
    pred = {k: set(s.after) for k, s in data.items()}
    if any(not ps <= data.keys() for ps in pred.values()):
        raise LookupError("incomplete message chain")
    for rows in series.values():
        rows.sort(key=lambda x: x.seq)
        for a, b in zip(rows, rows[1:]):
            if a.seq == b.seq:
                raise ValueError("reused sequence")
            pred[b.key].add(a.key)
    upper = {k: min(s.hi, s.received) for k, s in data.items()}
    for k, s in data.items():
        pred[k].update(j for j in data if upper[j] < s.lo)
    order = tuple(TopologicalSorter(pred).static_order())
    early = {}
    for k in order:
        early[k] = max([data[k].lo] + [early[j]+1 for j in pred[k]])
        if early[k] > upper[k]:
            raise ValueError("infeasible timing")
    return pred, early


def before(pred, first, last):
    if first not in pred or last not in pred:
        raise KeyError("event not yet available")
    todo, visited = list(pred[last]), set()
    while todo:
        item = todo.pop()
        if item == first:
            return True
        if item not in visited:
            visited.add(item)
            todo.extend(pred[item])
    return False


def budget(now, due, report=2, reserve=1, step=2, cap=7):
    if min(report, reserve, cap) < 0 or step <= 0:
        raise ValueError("invalid costs")
    if due is None:
        return cap
    left = due - now - report - reserve
    if left < 0:
        raise TimeoutError("cannot guarantee timely report")
    return min(cap, left // step)


def samples():
    return [Sample("A", "camera:1", 1, 1, 3, 7),
            Sample("B", "pad:1", 1, 2, 5, 5),
            Sample("C", "camera:1", 2, 3, 6, 6),
            Sample("D", "lock:2", 1, 3, 7, 8, ("A",))]


if __name__ == "__main__":
    for now in (6, 8):
        pred, times = view(samples(), now)
        print(now, sorted(times.items()), sorted((j, k) for k in pred for j in pred[k]))
    print(budget(8, 18), budget(8, None), budget(15, 18))
