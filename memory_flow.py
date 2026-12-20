"""Four leaky scalar projections and a comparison with kernel.Workspace."""
from math import fsum, isfinite, tanh

from kernel import Workspace, decay


class Leak:
    def __init__(self, edges, taus, state, phi=tanh):
        self.edges = tuple(tuple(row) for row in edges)
        self.taus, self.state = tuple(taus), tuple(state)
        n = len(self.edges)
        if not n or n != len(self.taus) or n != len(self.state):
            raise ValueError("shape")
        if not all(isfinite(t) and t > 0 for t in self.taus):
            raise ValueError("time constants")
        if not all(isfinite(x) for x in self.state):
            raise ValueError("state")
        for row in self.edges:
            if not all(type(j) is int and 0 <= j < n and isfinite(w) for j, w in row):
                raise ValueError("bad edge")
        self.phi = phi

    def bound(self, dt):
        """Difference multiplier, assuming phi is 1-Lipschitz and inputs are shared."""
        if not isfinite(dt) or dt < 0:
            raise ValueError("step")
        return max(decay(1., fsum(abs(w) for j, w in row), dt, tau)
                   for row, tau in zip(self.edges, self.taus))

    def step(self, dt, inputs):
        old = self.state
        if len(old) != len(inputs) or not all(isfinite(u) for u in inputs):
            raise ValueError("inputs")
        nxt = []
        for i, row in enumerate(self.edges):
            drive = fsum(w * old[j] for j, w in row) + inputs[i]
            if not isfinite(drive):
                raise ValueError("nonfinite drive")
            y = decay(old[i], self.phi(drive), dt, self.taus[i])
            if not isfinite(y):
                raise ValueError("nonfinite update")
            nxt.append(y)
        self.state = tuple(nxt)
        return self.state


ROWS = (((1, .2), (2, .15), (3, -.1)), ((0, .45), (3, .05)),
        ((1, .35), (3, .1)), ((1, .1), (2, .3)))
TAUS = (1, 4, 16, 64)


def trajectory(steps=16):
    left = Leak(ROWS, TAUS, (1., 0., 0., 0.))
    right = Leak(ROWS, TAUS, (0., 0., 0., 0.))
    for k in range(1, steps+1):
        u = ((.8 if k % 2 else -.8), 0., 0., 0.)
        x, y = left.step(1., u), right.step(1., u)
        gap = max(abs(a-b) for a, b in zip(x, y))
        yield k, x, gap, left.bound(1.)**k


def compare():
    from math import log
    rows = (((1, 1.),), ((0, 1.),))
    ref = Workspace(rows)
    model = Leak([[(j, .5*w) for j, w in row] for row in rows],
                 (1/log(2),)*2, (0., 0.), phi=lambda x: x)
    for k in range(1, 17):
        inputs = (float(k <= 4 or k >= 13), 0.)
        events = ref.tick(inputs)
        x = model.step(1, tuple(.5*u for u in inputs))
        yield k, x, ref.z, tuple(events)


if __name__ == "__main__":
    for k, x, gap, limit in trajectory():
        if k in (1, 4, 8, 15, 16):
            print(k, *(round(v, 6) for v in (*x, gap, limit)))
    for k, x, ref, events in compare():
        if events:
            print(k, events)
