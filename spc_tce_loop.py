"""Chapter 54. Scalar saturated cognitive plant and finite simplex diagnostics."""
from dataclasses import dataclass
from math import fsum, inf, isfinite, log, isclose


def distribution(p):
    p = tuple(p)
    if (not p or any(not 0 <= x <= 1 for x in p)
            or not isclose(fsum(p), 1, rel_tol=0, abs_tol=1e-12)):
        raise ValueError("distribution")
    return p


def kl(q, p):
    q,p = distribution(q), distribution(p)
    if len(q) != len(p):
        raise ValueError("shape")
    if any(x and not y for x,y in zip(q,p)):
        return inf
    return fsum(x*(log(x)-log(y)) for x,y in zip(q,p) if x)


def project_first(p, target):
    """I-projection to probabilities with q[0]=target. Requires full support."""
    p = distribution(p)
    if min(p) <= 0 or len(p) < 2 or not 0 < target < 1:
        raise ValueError("interior required")
    tail = fsum(p[1:])
    return distribution((target,) + tuple((x/tail)*(1-target) for x in p[1:]))


@dataclass(frozen=True)
class Tick:
    k: int
    before: float
    observed: float
    fast: float
    slow: float
    request: float
    executed: float
    after: float


def simulate(disturbances, gain=.7, delay=0, limit=.25, fast=.8, slow=.2):
    """x is signed excess over reference. Command from end of k affects k+1."""
    if (not all(map(isfinite,(gain,limit,fast,slow))) or gain < 0 or limit < 0
            or not 0 < slow < fast <= 1 or type(delay) is not int or delay < 0):
        raise ValueError("configuration")
    xs = [0.]
    f=s=0.
    for k, w in enumerate(disturbances):
        if not isfinite(w):
            raise ValueError("disturbance")
        obs=xs[max(0,k-delay)]
        f=fast*obs+(1-fast)*f
        s=slow*obs+(1-slow)*s
        req=-gain*f
        u=max(-limit,min(limit,req))
        x=.9*xs[-1]+u+w
        if not all(map(isfinite,(f,s,req,x))):
            raise ArithmeticError("overflow")
        yield Tick(k,xs[-1],obs,f,s,req,u,x)
        xs.append(x)


if __name__ == "__main__":
    p,r=(.2,.3,.5),(.4,.2,.4)
    q=project_first(p,.4)
    print(q,kl(r,p),kl(r,q),kl(q,p))
    for row in simulate([.6]+[0]*7):
        print(row.k,*[round(s,5) for s in tuple(vars(row).values())[1:]])
