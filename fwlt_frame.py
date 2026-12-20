"""Chapter 48. Single-writer scalar attention reference, no learned weights or I/O."""
from dataclasses import dataclass
from math import exp, fsum, isfinite


@dataclass(frozen=True)
class Item:
    key: str
    revision: int
    arrives: int
    expires: int
    score: float
    value: float
    allowed: bool = True


def admit(items, required, now, capacity):
    """One slot per key. Caller supplies authenticated revisions and a bounded batch."""
    if not isinstance(capacity, int) or capacity < 0:
        raise ValueError("capacity")
    latest = {}
    seen = {}
    for item in items:
        if item.arrives > now:
            continue
        if (not item.key or item.revision < 0 or item.arrives >= item.expires
                or not isfinite(item.score) or not -1 <= item.value <= 1):
            raise ValueError("bad item")
        tag = (item.key, item.revision)
        if tag in seen and seen[tag] != item:
            raise ValueError("conflicting revision")
        seen[tag] = item
        if item.key not in latest or latest[item.key].revision < item.revision:
            latest[item.key] = item
    valid = {k: v for k, v in latest.items() if v.allowed and now < v.expires}
    need = set(required)
    if need - valid.keys():
        raise LookupError("mandatory input missing")
    if len(need) > capacity:
        raise BufferError("mandatory input exceeds capacity")
    rank = sorted(valid.values(), key=lambda v: (v.key not in need, -v.score, v.key))
    return tuple(rank[:capacity])


@dataclass(frozen=True)
class Frame:
    version: int = 0
    draft: tuple = (0., 0.)
    outputs: tuple = (0., 0.)


def advance(old, inputs, gain=0.5):
    """Identity Q/K/V. Both heads read the old frame. No event follows automatically."""
    if not (0 <= gain <= 1 and old.draft and old.outputs):
        raise ValueError("gain or empty region")
    state = old.draft + old.outputs
    keys = tuple(item.value for item in inputs) + state
    if not all(-1 <= v <= 1 for v in keys):
        raise ValueError("out of domain")
    def update(q):
        logits = tuple(q * v for v in keys)
        offset = max(logits)
        w = tuple(exp(x - offset) for x in logits)
        read = fsum(a * v for a, v in zip(w, keys)) / fsum(w)
        return min(1., max(-1., (1 - gain) * q + gain * read))
    result = tuple(map(update, state))
    n = len(old.draft)
    return Frame(old.version + 1, result[:n], result[n:])


def publish(current, candidate, captured, live):
    """Run in one serialized commit section. Recompute live admission at commit time."""
    if candidate.version != current.version + 1 or captured != live:
        raise RuntimeError("discard stale update")
    return candidate


if __name__ == '__main__':
    event = Item("fork", 1, 0, 3, 10, 1.)
    snapshot = admit([event], {"fork"}, 0, 1)
    old = Frame()
    candidate = advance(old, snapshot)
    current = publish(old, candidate, snapshot, admit([event], {"fork"}, 1, 1))
    print(current)
    print(publish(current, advance(current, snapshot), snapshot, admit([event], {"fork"}, 2, 1)))
