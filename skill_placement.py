"""Finite context compatibility, shared-prefix encoding and amortization."""
from dataclasses import dataclass
from math import expm1, log
from struct import pack, unpack_from


@dataclass(frozen=True)
class Scene:
    color: str
    grip: str
    accepted: frozenset[str]


SCENES = (
    Scene("gray", "dry", frozenset(("walk","short"))),
    Scene("gray", "wet", frozenset(("wait",))),
    Scene("white", "dry", frozenset(("walk",))),
    Scene("white", "wet", frozenset(("short","wait"))),
)


def compile_table(rows, key):
    groups = {}
    for row in rows:
        k = key(row)
        groups[k] = groups.get(k, row.accepted) & row.accepted
    chosen = {k:min(v) for k,v in groups.items() if v}
    conflicts = tuple(k for k,v in groups.items() if not v)
    return chosen, conflicts


def encode(prefix, items, share):
    if len(prefix) != 12 or not items:
        raise ValueError("fixed protocol")
    head = pack(">BH", int(share), len(items))
    body = b"".join((b"" if share else prefix) + pack(">HIB", *item) for item in items)
    return head + (prefix if share else b"") + body


def decode(data):
    share,n = unpack_from(">BH", data)
    if share not in (0,1) or n == 0 or len(data) != 3 + share*12 + n*(7+12*(1-share)):
        raise ValueError("corrupt message")
    p = 3
    if share:
        prefix = data[p:p+12]
        p += 12
    items = []
    for _ in range(n):
        if not share:
            prefix = data[p:p+12]
            p += 12
        items.append((prefix, *unpack_from(">HIB", data, p)))
        p += 7
    return items


def benefit(days, rate=3, unit=4, fixed=60, half=10, discount=0.):
    if days < 0 or half <= 0 or discount < 0:
        raise ValueError("time scale")
    b = discount + log(2)/half
    return rate*unit*(-expm1(-b*days))/b - fixed


if __name__ == "__main__":
    for key in [lambda x:x.color,lambda x:x.grip]:
        print(compile_table(SCENES,key))
    for share in [False,True]:
        data = encode(b"MEASURE-0012",[(i,1000+i,int(i==2)) for i in range(4)],share)
        print(len(data),len(decode(data)))
    print([round(benefit(t),3) for t in (5,10,30)])
