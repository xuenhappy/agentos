"""Ch. 27. A synthetic two-position gauge, with no device or network I/O."""
from dataclasses import dataclass, asdict
from json import dumps, loads

PORTS = frozenset({
    ("camera", "work", "reading"),
    ("structure", "work", "bias"),
    ("work", "body", "request"),
    ("ruler", "episode", "verified_pair"),
    ("episode", "structure", "calibration"),
})


@dataclass(frozen=True)
class Gauge:
    n: int = 0
    bias_sum: int = 0
    last: tuple | None = None

    def __post_init__(self):
        if type(self.n) is not int or type(self.bias_sum) is not int:
            raise ValueError("integer fields")
        if self.n < 0 or (self.n == 0) != (self.last is None):
            raise ValueError("counter/episode mismatch")
        if self.n == 0 and self.bias_sum != 0:
            raise ValueError("empty prior")
        if self.last is not None and (type(self.last) is not tuple or
                                      len(self.last) != 2 or
                                      any(type(x) is not int for x in self.last)):
            raise ValueError("pair")
        if self.n == 1 and self.bias_sum != self.last[0] - self.last[1]:
            raise ValueError("inconsistent first episode")

    def save(self):
        return dumps(asdict(self), sort_keys=True)

    @classmethod
    def restore(cls, raw):
        row = loads(raw)
        if set(row) != {"n", "bias_sum", "last"}:
            raise ValueError("snapshot fields")
        if row["last"] is not None:
            row["last"] = tuple(row["last"])
        return cls(**row)


def route(src, dst, kind):
    edge = (src, dst, kind)
    if edge not in PORTS:
        raise PermissionError(edge)
    return edge


def step(s, reading, ruler=None, recall=True):
    """One synchronized pair per call at most. The ruler confirms position only."""
    if type(reading) is not int or (ruler is not None and type(ruler) is not int):
        raise ValueError("integer scales only")
    edges = [route("camera", "work", "reading")]
    if s.n and recall:
        edges.append(route("structure", "work", "bias"))
        high = s.n * (reading - 50) >= s.bias_sum
    else:
        high = reading >= 50
    edges.append(route("work", "body", "request"))
    request = "upper" if high else "lower"
    if ruler is None:
        return s, request, "unknown", tuple(edges)
    edges.append(route("ruler", "episode", "verified_pair"))
    edges.append(route("episode", "structure", "calibration"))
    new = Gauge(s.n + 1, s.bias_sum + reading - ruler, (reading, ruler))
    return new, request, "measured", tuple(edges)


def run():
    rows = []
    for value in (49, 55):
        before = Gauge()
        for _ in range(2):
            before = step(before, 52, value)[0]
        after = Gauge.restore(before.save())
        rows.append(dict(snapshot=loads(before.save()),
                         live=step(before, 52)[1],
                         restored=step(after, 52)[1],
                         blocked=step(after, 52, recall=False)[1],
                         disconnected=step(after, 52)[2]))
    return rows


if __name__ == "__main__":
    print(dumps(run(), indent=2))
