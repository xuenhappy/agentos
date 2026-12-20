"""Chapter 119. Synthetic signed residuals, alarm latching, shadow trials."""
from dataclasses import dataclass
from math import isfinite


class Gate:
    def __init__(self):
        self.up = self.down = 0.
        self.pending = False
        self.last = -1
        self.safe_ticks = 0

    def tick(self, seq, residual, confidence=1., margin=1., authorized=True, hard=False):
        if type(seq) is not int or seq <= self.last:
            raise ValueError("stale sample")
        gap = seq != self.last + 1
        self.last = seq
        valid = (all(isfinite(x) for x in (residual, confidence, margin))
                 and 0 <= confidence <= 1 and abs(residual) <= 10)
        if valid and not gap:
            self.up = max(0., .75 * self.up + residual - .2)
            self.down = max(0., .75 * self.down - residual - .2)
        score = max(self.up, self.down)
        if hard or (valid and margin <= 0):
            reason = "protect"
        elif not authorized:
            reason = "authorization"
        elif not valid or gap:
            reason = "incomplete"
        elif confidence < .7 or margin < .1:
            reason = "domain"
        elif score >= 1.:
            reason = "drift"
        else:
            reason = None
        if reason is not None:
            self.pending = True
            self.safe_ticks = 0
            return reason
        if self.pending:
            self.safe_ticks = self.safe_ticks + 1 if score < .4 else 0
            return "held"
        return "local"

    def acknowledge(self):
        if not self.pending or self.safe_ticks < 2:
            return False
        self.pending = False
        self.safe_ticks = 0
        return True


@dataclass(frozen=True)
class Trial:
    case: str
    site: str
    period: int
    ok: bool
    saved: float
    exit_ok: bool
    in_domain: bool = True


def shadow(rows, sites=("dry", "soft"), periods=(1, 2)):
    expected = {(s, p) for s in sites for p in periods}
    seen = set()
    buckets = {k: [0, 0.] for k in expected}
    outside = 0
    for r in rows:
        key = r.site, r.period
        if not r.case or r.case in seen or key not in buckets or not isfinite(r.saved):
            raise ValueError("invalid shadow sample")
        seen.add(r.case)
        if not r.exit_ok:
            return "exit-failed"
        if not r.in_domain:
            outside += 1
            continue
        if not r.ok:
            return "regression"
        buckets[key][0] += 1
        buckets[key][1] += r.saved
    if not expected or not outside or any(n < 2 for n, _ in buckets.values()):
        return "missing"
    if any(delta <= 0 for _, delta in buckets.values()):
        return "no-benefit"
    return "candidate"


def fixture():
    return [Trial(f"{s}:{p}:{i}", s, p, True, 3-i, True)
            for s in ("dry", "soft") for p in (1, 2) for i in range(2)] + [
            Trial("unknown", "soft", 2, False, -1., True, False)]


if __name__ == "__main__":
    gate = Gate()
    for k, r in enumerate([.6] * 4 + [0.] * 4):
        event = gate.tick(k, r)
        print(k, round(gate.up, 6), event, gate.safe_ticks)
    print("ack", gate.acknowledge(), "shadow", shadow(fixture()))
