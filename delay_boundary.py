"""Finite exact arithmetic for a scalar feedback example, in sampling ticks."""
from fractions import Fraction
import json


def replay(gain, lag, steps=12):
    if type(lag) != int or lag not in (0, 1):
        raise ValueError("this example covers zero and one tick only")
    if type(steps) != int or steps < 0:
        raise ValueError("nonnegative integer required")
    k = Fraction(gain)
    history = [Fraction(1), Fraction(1)]  # residuals at -1 and 0
    for _ in range(steps):
        history.append(history[-1] - k * history[-1-lag])
    return history[1:]


def stable(gain, lag):
    if type(lag) != int or lag not in (0, 1):
        raise ValueError("unsupported lag")
    return 0 < Fraction(gain) < 2-lag


def cases():
    return [{"gain": k, "lag": d, "asymptotically_stable": stable(k, d),
             "trajectory": [str(v) for v in replay(k, d)]}
            for k in ("3/4", "1", "5/4") for d in (0, 1)]


if __name__ == "__main__":
    print(json.dumps(cases(), indent=2))

