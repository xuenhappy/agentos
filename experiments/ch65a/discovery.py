"""Chapter 65A. Selecting a question, fitting a local rule and testing a frozen version.

The simulator knows the latent family. The proposal and deployment functions do not.
Every action is independently compared to a frozen, zero-output reference in its own scope.
"""
from math import comb, lgamma, log
import numpy as np
import baseline as b

A, H, D, Q = b.ACTIONS, b.HISTORY, b.D, 4
N_FIT, N_CHECK, N_TEST = 48, 40, 64
METRICS = ("question", "offered", "fitted", "committed", "correct_commit",
           "bad_commit", "target_acc", "all_acc", "stable_revert", "flip_revert",
           "flip_before", "flip_after", "protected_diff")
# name, cue probability, replay count, addressing mode, null data
SCENARIOS = [
    ("k16", .25, 16, "near", False),
    ("k32", .25, 32, "near", False),
    ("k64", .25, 64, "near", False),
    ("k128", .25, 128, "near", False),
    ("no_cue", 0., 64, "near", False),
    ("self", .25, 64, "self", False),
    ("random_q", .25, 64, "random_q", False),
    ("null", .25, 64, "near", True),
]


def generate(seed, cue_prob, null=False):
    rng = np.random.default_rng(seed)
    fam = rng.permutation(np.arange(A) % b.FAMILIES)
    pair = np.array(b.PAIRS)[rng.choice(len(b.PAIRS), b.FAMILIES, replace=False)]
    polarity = rng.integers(2, size=b.FAMILIES)
    useful = rng.integers(Q, size=b.FAMILIES)
    w = rng.random((A, H))
    prior = np.where(w < cue_prob, 4 * fam[:, None] + rng.integers(4, size=w.shape),
                     rng.integers(b.CUES, size=w.shape))
    prior = rng.permutation(b.CUES)[prior]
    priority = rng.random(w.shape)
    ids = np.arange(A)

    def block(n, invert=False):
        x = rng.integers(2, size=(A, n, D), dtype=np.int8)
        y = rng.integers(2, size=(A, n, Q), dtype=np.int8)
        noise = rng.random((A, n)) < b.NOISE
        if not null:
            u, v = pair[fam].T
            y[ids, :, useful[fam]] = (x[ids, :, u] ^ x[ids, :, v] ^
                                      polarity[fam, None] ^ noise ^ int(invert))
        return x, y

    # Rows never pass from one block to another. All are drawn before fitting.
    data = [block(H), block(N_FIT), block(N_CHECK), block(N_TEST),
            block(N_CHECK), block(N_CHECK, True), block(N_TEST, True)]
    truth = [(int(useful[f]), tuple(pair[f])) for f in fam]
    return prior, priority, data, truth


def index_history(prior, priorities, history, keep):
    """The retained sample uses the smallest independent priorities in a stream."""
    hist = np.zeros((A, b.CUES))
    p = np.full((A, keep), np.inf)
    x = np.zeros((A, keep, D), dtype=np.int8)
    y = np.zeros((A, keep, Q), dtype=np.int8)
    for t in range(H):
        hist[np.arange(A), prior[:, t]] += 1
        slots = p.argmax(axis=1)
        rows = np.flatnonzero(priorities[:, t] < p[np.arange(A), slots])
        cols = slots[rows]
        p[rows, cols] = priorities[rows, t]
        x[rows, cols] = history[0][rows, t]
        y[rows, cols] = history[1][rows, t]
    hist /= np.linalg.norm(hist, axis=1, keepdims=True)
    sim = hist @ hist.T
    np.fill_diagonal(sim, -np.inf)
    return np.argsort(-sim, axis=1)[:, :4], x, y


def log_mass(y, cells=None):
    """Total prequential natural log score for independent uniform Beta priors."""
    if cells is None:
        cells = np.zeros(len(y), dtype=int)
    n = np.bincount(cells)
    s = np.bincount(cells, weights=y, minlength=len(n))
    return sum(lgamma(1 + a) + lgamma(1 + c - a) - lgamma(2 + c)
               for a, c in zip(s, n))


def discover(x, y, seed, random_q=False):
    # One preview vote per candidate. These scores are never used as new evidence.
    rng = np.random.default_rng(seed)
    candidates, scores = [], []
    for q in range(Q):
        pairs = b.propose(x, y[:, q], rng.random(D) * 1e-8, rng.permutation(len(b.PAIRS)))
        base = log_mass(y[:, q])
        scores.append(max(log_mass(y[:, q], x[:, j] + 2*x[:, k]) - base - log(len(pairs))
                          for j, k in pairs))
        candidates.append(pairs)
    q = int(rng.integers(Q)) if random_q else int(np.argmax(scores))
    return q, candidates[q]


def predict(model, x):
    pair, p = model
    if pair is None:
        return np.zeros(len(x), dtype=np.int8)
    return (p[x[:, pair[0]] + 2*x[:, pair[1]]] >= .5).astype(np.int8)


def gate(old, new, y):
    # Conditional on discordance, use a one-sided exact binomial tail once.
    wins = int(np.count_nonzero((new == y) & (old != y)))
    losses = int(np.count_nonzero((new != y) & (old == y)))
    n = wins + losses
    tail = sum(comb(n, i) for i in range(wins, n+1)) / (2**n)
    return (wins - losses) * 10 >= len(y) and tail <= .01


def evaluate(q, pairs, blocks, truth, null, with_reward=False):
    (xt, yt), (xv, yv), (xx, yy), (xs, ys), (xr, yr), (xz, yz) = blocks
    model = b.fit(pairs, xt, yt[:, q])
    zero = np.zeros(N_CHECK, dtype=np.int8)
    accepted = model[0] is not None and gate(zero, predict(model, xv), yv[:, q])
    out = np.zeros_like(yy)
    if accepted:
        out[:, q] = predict(model, xx)
    protected = np.arange(Q) != q
    stable = accepted and gate(predict(model, xs), zero, ys[:, q])
    flip = accepted and gate(predict(model, xr), zero, yr[:, q])
    before = np.zeros_like(yz)
    if accepted:
        before[:, q] = predict(model, xz)
    after = np.zeros_like(yz) if flip else before
    # The feedback to the routing policy uses only the admission phase, never test data.
    reward = 0.0
    if accepted:
        reward = float((predict(model, xv) == yv[:, q]).mean() - (zero == yv[:, q]).mean())
    # Only the following scoring step has access to the hidden question and pair.
    target, pair = truth
    right_q = not null and q == target
    offered = right_q and pair in pairs
    fitted = right_q and model[0] == pair
    correct = accepted and fitted
    metrics = np.array([right_q, offered, model[0] is not None, accepted, correct,
                     accepted and not correct, (out[:, target] == yy[:, target]).mean(),
                     (out == yy).mean(), stable, flip,
                     (before[:, target] == yz[:, target]).mean(),
                     (after[:, target] == yz[:, target]).mean(),
                     (out[:, protected] != 0).mean()], dtype=float)
    return (metrics, reward) if with_reward else metrics


def run_world(seed, scenario):
    _, cue, k, mode, null = scenario
    prior, priority, blocks, truth = generate(seed, cue, null)
    neighbors, hist_x, hist_y = index_history(prior, priority, blocks.pop(0),
                                               k if mode == "self" else k // 4)
    del prior, priority
    scores = []
    for action in range(A):
        ids = [action] if mode == "self" else neighbors[action]
        x, y = hist_x[ids].reshape(k, D), hist_y[ids].reshape(k, Q)
        q, pairs = discover(x, y, seed * A + action, mode == "random_q")
        later = [(xx[action], yy[action]) for xx, yy in blocks]
        scores.append(evaluate(q, pairs, later, truth[action], null))
    return np.mean(scores, axis=0)


def route_trial(seed, cue):
    """Paired evaluation of two read routes under the same storage limit.

    The evaluator computes both routes for counterfactual comparisons. Only the reward of
    the selected route enters the next decision. Selection precedes either computation.
    """
    prior, priority, blocks, truth = generate(seed, cue)
    neighbors, hist_x, hist_y = index_history(prior, priority, blocks.pop(0), 16)
    del prior, priority
    policy_rng = np.random.default_rng(seed + 600000)
    count, total = np.zeros(2), np.zeros(2)
    rows = []
    for action in range(A):
        if action < 2:
            choice = action
        elif policy_rng.random() < .12:
            choice = int(policy_rng.integers(2))
        else:
            choice = int(np.argmax(total / (1 + count)))
        later = [(xx[action], yy[action]) for xx, yy in blocks]
        evaluations = []
        for ids in (neighbors[action], [action]):
            x = hist_x[ids].reshape(-1, D)
            y = hist_y[ids].reshape(-1, Q)
            q, pairs = discover(x, y, seed * A + action)
            evaluations.append(evaluate(q, pairs, later, truth[action], False, True))
        count[choice] += 1
        total[choice] += evaluations[choice][1]
        j = METRICS.index("target_acc")
        rows.append([evaluations[0][0][j], evaluations[1][0][j], evaluations[choice][0][j],
                     int(choice == 0), 64 if choice == 0 else 16])
    return dict(zip(("peer", "self", "policy", "peer_freq", "reads"), np.mean(rows, axis=0)))
