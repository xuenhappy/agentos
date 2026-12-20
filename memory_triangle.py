"""Ch. 31. Six directed operations and a finite query lower bound, on a CPU."""
from dataclasses import dataclass
from itertools import product
from collections import defaultdict
import json


@dataclass(frozen=True)
class Context:
    site: str
    tick: int
    closed: int
    source: str = "meter"

    def __post_init__(self):
        if (not self.site or type(self.tick) is not int or self.tick < 0 or
                type(self.closed) is not int or self.closed not in (0,1)):
            raise ValueError("observation")


@dataclass(frozen=True)
class Episode:
    key: str
    start: int
    end: int
    evidence: Context


@dataclass(frozen=True)
class Rule:
    site: str
    version: int
    p: float
    causes: tuple


@dataclass(frozen=True)
class Hold:
    key: str
    site: str
    version: int
    issued: int
    expires: int


def record(history, key, start, now):
    if not key or type(start) is not int or not 0 <= start <= now.tick:
        raise ValueError("bad interval/key")
    if now.source != "meter":
        raise PermissionError("observed records only")
    e = Episode(key, start, now.tick, now)
    prev = history.get(key)
    if prev is not None and prev != e:
        raise ValueError("event key conflict")
    history[key] = e
    return e


def recall(history, site, tick, limit=1):
    if type(limit) is not int or limit < 0:
        raise ValueError("budget")
    rows = [e for e in history.values() if e.end < tick and e.evidence.site == site]
    return tuple(sorted(rows, key=lambda e: (-e.end, e.key))[:limit])


def consolidate(history, site, tick, version=1):
    rows = recall(history, site, tick, len(history))
    if not rows:
        raise ValueError("no observations")
    if len({e.end for e in rows}) != len(rows):
        raise ValueError("more than one observation in the same sampling slot")
    return Rule(site, version, sum(e.evidence.closed for e in rows)/len(rows),
                tuple(e.key for e in rows))


def interpret(e, rule):
    if e.evidence.site != rule.site:
        raise ValueError("scope")
    return e.key, rule.version, e.evidence.closed - rule.p


def activate(rule, site, tick, hold=None):
    if site != rule.site:
        raise ValueError("scope")
    if hold and hold.site == site and hold.version == rule.version and hold.issued <= tick < hold.expires:
        return None
    return rule.p


def correct(history, key, now, rule, checked, lifetime=2):
    """A short-lived restriction over a rule, without inventing a new observed fact."""
    if (checked is not True or now.site != rule.site or now.closed != 1
            or now.source != "meter" or type(lifetime) is not int or lifetime <= 0):
        raise PermissionError("unsupported correction")
    record(history, key, history[key].start if key in history else now.tick, now)
    return Hold(key, now.site, rule.version, now.tick, now.tick+lifetime)


def project(bits):
    return bits[-1], sum(bits), bits.index(1)+1 if 1 in bits else None


def classes(n):
    if type(n) is not int or not 1 <= n <= 16:
        raise ValueError("bounded demonstration")
    groups = defaultdict(set)
    for seq in product((0,1), repeat=n):
        last, count, first = project(seq)
        groups[(last,count)].add(first)
    return len(groups), sum(len(items)>1 for items in groups.values())


def exercise(seq):
    hist = {}
    for i, v in enumerate(seq,1):
        record(hist, f"e{i}",i-1,Context("gate",i,v))
    r = consolidate(hist,"gate",4)
    last = recall(hist,"gate",4)[0]
    before = interpret(last,r)
    correction = correct(hist, "e4", Context("gate",4,1), r, True)
    return dict(first=project(seq)[2], recalled=last.key, p=r.p, interpretation=before,
                at5=activate(r,"gate",5,correction), at6=activate(r,"gate",6,correction),
                corrected_p=consolidate(hist,"gate",6,2).p)


def run():
    return {"100":exercise((1,0,0)), "010":exercise((0,1,0)),
            "classes": {n:classes(n) for n in (3,4,8,12)}}


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
