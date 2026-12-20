"""Chapter 70. Exact live-load scheduling of small, pure, single-use DAGs.

An output is released immediately after its last consumer. A new result,
scratch and every previously live input coexist until verification succeeds.
The sink's output is delivered immediately. No re-computation or spilling
is allowed during one pass. Replanning invalidates evidence, not actions.
"""
from collections import deque
from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Step:
    key: str
    parents: tuple[str, ...]
    output: int
    scratch: int = 0


def graph(steps):
    seq = tuple(steps)
    ids = {s.key: i for i, s in enumerate(seq)}
    if len(ids) != len(seq) or any(type(k) is not str or not k for k in ids):
        raise ValueError("each step must have a unique name")
    incoming, outgoing = [], [0] * len(seq)
    for i, s in enumerate(seq):
        if any(type(x) is not int or x < 0 for x in (s.output, s.scratch)):
            raise ValueError("load must be a nonnegative integer")
        if len(set(s.parents)) != len(s.parents) or not all(p in ids for p in s.parents):
            raise ValueError("missing or repeated dependency")
        mask = 0
        for p in s.parents:
            mask |= 1 << ids[p]
            outgoing[ids[p]] |= 1 << i
        incoming.append(mask)
    return seq, ids, incoming, outgoing


def optimum(steps):
    """Return the smallest peak and one witness. Costs of the planner are separate."""
    seq, _, incoming, outgoing = graph(steps)
    if len(seq) > 18:
        raise ValueError("exact reference limited to 18 steps")
    last = (1 << len(seq)) - 1
    best = {0: 0}
    prev = {}
    for done in range(last):
        if done not in best:
            continue
        live = sum(s.output for i, s in enumerate(seq)
                   if done & (1 << i) and outgoing[i] & ~done)
        for i, s in enumerate(seq):
            flag = 1 << i
            if done & flag or incoming[i] & ~done:
                continue
            child = done | flag
            peak = live + s.scratch + s.output
            cost = max(best[done], peak)
            if child not in best or cost < best[child]:
                best[child] = cost
                prev[child] = (done, s.key, live, peak)
    if last not in best:
        raise ValueError("cyclic dependencies")
    trace = []
    current = last
    while current:
        current, key, live, peak = prev[current]
        trace.append(dict(step=key, live=live, peak=peak))
    return dict(min_peak=best[last], schedule=trace[::-1])


class Verified:
    """Sequential receipt gate. All issued tickets are local, not network credentials."""
    def __init__(self, steps):
        self.seq, self.ids, self.inc, self.out = graph(steps)
        self.closed = 0
        self.issued = {}
        self.next_id = 0
        # Kahn pass detects cycles before accepting any work.
        todo = self.inc.copy()
        queue = deque(i for i, deps in enumerate(todo) if deps == 0)
        count = 0
        while queue:
            i = queue.popleft()
            count += 1
            for j in self._children(i):
                todo[j] &= ~(1 << i)
                if not todo[j]:
                    queue.append(j)
        if count != len(self.seq):
            raise ValueError("cyclic dependencies")

    def _children(self, i):
        bits = self.out[i]
        while bits:
            flag = bits & -bits
            yield flag.bit_length() - 1
            bits ^= flag

    def ready(self):
        return [s.key for i, s in enumerate(self.seq) if not self.closed & (1 << i)
                and s.key not in self.issued and not self.inc[i] & ~self.closed]

    def begin(self, key):
        if key not in self.ready():
            raise ValueError("not ready")
        self.next_id += 1
        self.issued[key] = self.next_id
        return self.next_id

    def receive(self, key, ticket, verified):
        if type(ticket) is not int or type(verified) is not bool:
            raise ValueError("ill-typed receipt")
        if self.issued.get(key) != ticket:
            return "stale"
        del self.issued[key]
        if not verified:
            return "retry"
        self.closed |= 1 << self.ids[key]
        return "accepted"

    def invalidate(self, key):
        """Invalidate the transitive dependents, including outstanding attempts."""
        pending = [self.ids[key]]
        seen = set()
        while pending:
            i = pending.pop()
            if i not in seen:
                seen.add(i)
                self.closed &= ~(1 << i)
                self.issued.pop(self.seq[i].key, None)
                pending.extend(self._children(i))
        return [self.seq[i].key for i in sorted(seen)]


ROUTE = (
    Step('site', (), 2, 1),
    Step('heat', (), 1),
    Step('power', (), 2),
    Step('path', ('site',), 2, 2),
    Step('thermal', ('heat', 'path'), 1, 1),
    Step('battery', ('power', 'path'), 1),
    Step('final', ('thermal', 'battery'), 1, 1),
)


def demo():
    result = optimum(ROUTE)
    evidence = Verified(ROUTE)
    for row in result['schedule']:
        key = row['step']
        ticket = evidence.begin(key)
        if key == 'final':
            result['invalidate'] = evidence.invalidate('heat')
            result['late_receipt'] = evidence.receive(key, ticket, True)
        else:
            evidence.receive(key, ticket, True)
    result['ready_after_change'] = evidence.ready()
    return result


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
