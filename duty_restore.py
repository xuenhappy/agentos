"""Chapter 180. Reconcile a duty snapshot with an authoritative event prefix.
Pure projection, no device or communication driver, identifiers scoped to a world.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Cut:
    world: str
    seq: int
    due: frozenset = frozenset()
    sent: frozenset = frozenset()
    attempts: frozenset = frozenset()

@dataclass(frozen=True)
class View:
    world: str
    seq: int
    observed: str
    operator: str
    allowed: frozenset

@dataclass(frozen=True)
class Receipt:
    world: str
    seq: int
    kind: str
    key: str

def restore(cut, tail, view, requested):
    """Replay an ordered, gap-free ledger into a read-only recovery proposal.

    An action key denotes a single immutable effect. Its issue and confirmation
    use separate records. Current grant and readiness must be checked again
    by the live executor under a fence before releasing any new effect.
    """
    if not cut.world or view.world != cut.world or cut.seq < 0:
        raise ValueError("world or initial position")
    due, sent, attempts = map(set, (cut.due, cut.sent, cut.attempts))
    if not sent <= attempts or not all(due | attempts):
        raise ValueError("invalid initial facts")
    cursor = cut.seq
    for e in tail:
        if not e.key or e.world != cut.world or e.seq != cursor + 1:
            raise ValueError("key, scope or order")
        cursor += 1
        if e.kind == "commit":
            due.add(e.key)
        elif e.kind == "close" and e.key in due:
            due.remove(e.key)
        elif e.kind == "issue" and e.key not in attempts:
            attempts.add(e.key)
        elif e.kind == "ack" and e.key in attempts:
            sent.add(e.key)  # another report of this receipt adds no action
        else:
            raise ValueError("invalid transition")
    if view.seq != cursor or not view.observed or not view.operator:
        raise ValueError("incomplete reconciliation")
    projection = Cut(cut.world, cursor, frozenset(due), frozenset(sent),
                     frozenset(attempts))
    pending = projection.attempts - projection.sent
    # A conservative whole-duty pause on an unresolved effect.
    review = frozenset() if pending else (frozenset(requested) & view.allowed) - attempts
    return projection, view, pending, review
