"""Auditable two-branch reduction of the dynamic FWLT loop, with synthetic feedback.

Only a low-rank query and a tied router are modelled, not a pretrained LLM.
Inside TCE, generation uses SPC, the published AHC background and the goal. Only the training loss
sees targets computed by replaying both interventions in the fixture.
"""
from dataclasses import dataclass, replace
from itertools import product
from math import exp, log, fsum, isfinite


@dataclass(frozen=True)
class Scene:
    r: int  # unresolved receipt dependencies
    b: int  # unresolved bridge dependencies
    goal: int  # +1 receipt, -1 route
    cue: int  # present confidence cue, not the outcome itself
    vigilance: float = 0.  # AHC output held fixed across candidate comparisons

    def __post_init__(self):
        if not 0 <= self.vigilance <= 1:
            raise ValueError('invalid AHC background')
        if any(type(x) is not int or x < 0 for x in (self.r, self.b)) or self.goal not in (-1, 1) or self.cue not in (-1, 1):
            raise ValueError("invalid observation")

    def spc_features(self):
        return self.r, self.b, self.goal*self.r, self.goal*self.b


def tick(state, branch):
    """Synthetic response to the branch which actually ran."""
    if branch not in ('R', 'B'):
        raise ValueError(branch)
    return replace(state, r=0 if branch == 'R' else state.r,
                   b=0 if branch == 'B' else state.b, cue=1)


def target(state):
    # Frozen target encoder of two counterfactual SPC successors in this fixture.
    after_r, after_b = tick(state, 'R'), tick(state, 'B')
    r_gain = (state.r - after_r.r)*(1 + state.goal/2)
    b_gain = (state.b - after_b.b)*(1 - state.goal/2)
    return r_gain-b_gain


def sigmoid(x):
    return 1/(1+exp(-x)) if x >= 0 else 1-1/(1+exp(x))


def ce(p, x):
    return max(0., x) - p*x + log(1+exp(-abs(x)))


@dataclass(frozen=True)
class Navigation:
    forecast: float
    alpha: float
    temperature: float


def decay(initial, elapsed, half_life):
    if not all(map(isfinite, (initial, elapsed, half_life))) or not (
            0 <= initial <= 1 and elapsed >= 0 and half_life > 0):
        raise ValueError('invalid AHC decay')
    return initial * 2**(-elapsed/half_life)


def generate(state, weights):
    # Four predictor weights followed by low-rank gain and log-temperature gain.
    forecast = fsum(a*b for a, b in zip(weights[:4], state.spc_features()))
    alpha = weights[4]*forecast
    log_t = -weights[5]*(state.cue-state.vigilance)
    if not all(map(isfinite, (forecast, alpha, log_t))):
        raise ValueError("non-finite generation")
    return Navigation(forecast, alpha, exp(max(-log(4), min(log(4), log_t))))


def apply(nav, x=(1., 1.)):
    # W0=I, B=(1/2,-1/2)^T, A=(1,0). Scaled keys are the two unit vectors.
    offset = .5*nav.alpha*x[0]
    q = (x[0]+offset, x[1]-offset)
    v = q[0]-q[1]
    return q, sigmoid(v), sigmoid(v/nav.temperature)


def step(state, weights, draw, allowed=('R','B')):
    """Only the sampled branch writes back. No navigation state persists."""
    if not 0 <= draw < 1 or not set(allowed) <= {'R', 'B'}:
        raise ValueError("invalid routing")
    if not allowed or state.r == state.b == 0:
        return state, None, None
    nav = generate(state, weights)
    _, _, p = apply(nav)
    choose_r = 'R' in allowed and ('B' not in allowed or draw < p)
    branch = 'R' if choose_r else 'B'
    return tick(state, branch), branch, nav


def scenes():
    for r,b,g,c in product(range(3), range(3), (-1,1), (-1,1)):
        if r+b:
            yield Scene(r,b,g,c)


def split():
    held = {(1,1),(0,1),(1,0)}
    return tuple(tuple(s for s in scenes() if ((s.r,s.b) in held) == test)
                 for test in (False, True))


def loss_gradient(weights, batch):
    if not batch or any(s.vigilance != 0 for s in batch):
        raise ValueError('the training fixture specifies only a neutral AHC background')
    loss = 0.
    grad = [0.]*6
    for s in batch:
        y = target(s)
        nav = generate(s, weights)
        z, a, t = nav.forecast, nav.alpha, nav.temperature
        _, attn, route = apply(nav)
        # Entropy-regularized teacher obtained from the verified counterfactual gains.
        pa, pr = sigmoid(y), sigmoid(y*2**s.cue)
        loss += .5*(z-y)**2 + ce(pa, a) + ce(pr, a/t)
        da = attn-pa + (route-pr)/t
        dz = (z-y) + weights[4]*da
        for j,x in enumerate(s.spc_features()):
            grad[j] += dz*x
        grad[4] += da*z
        if abs(weights[5]*s.cue) < log(4):
            grad[5] += (route-pr)*(a/t)*s.cue
    return loss/len(batch), tuple(x/len(batch) for x in grad)


def train(steps=1200):
    batch, _ = split()
    weights = (0.,0.,0.,0.,.5,0.)
    for _ in range(steps):
        _, gradient = loss_gradient(weights, batch)
        weights = tuple(x-.1*g for x,g in zip(weights, gradient))
    return weights


def scores(weights, mode):
    if mode not in ('static','temperature','direction','joint'):
        raise ValueError(mode)
    err = []
    correct = []
    for s in split()[1]:
        nav = generate(s, weights)
        if mode in ('static','temperature'):
            nav = replace(nav, alpha=0.)
        if mode in ('static','direction'):
            nav = replace(nav, temperature=1.)
        _, _, prob = apply(nav)
        y = target(s)
        err.append(abs(prob - sigmoid(y*2**s.cue)))
        correct.append((prob-.5)*y > 0)
    return sum(correct), fsum(err)/len(err)


if __name__ == '__main__':
    w = train()
    print('training / holdout:', tuple(map(len, split())))
    print('weights:', w)
    for m in ['static', 'temperature', 'direction', 'joint']:
        print(m, scores(w,m))
    s = Scene(1,1,1,-1)
    for draw in (.5,.5):
        nxt, branch, nav = step(s,w,draw)
        print(s,nav,apply(nav),branch,nxt)
        s = nxt

    # Single-factor intervention outside the training distribution.
    for h in (0., decay(1., 1., 1.)):
        s = Scene(0,1,1,1,h)
        _, branch, nav = step(s,w,.30)
        print('AHC:', h, 'p(R):', apply(nav)[2], 'choice:', branch,
              'with R revoked:', step(s,w,.30,('B',))[1])
