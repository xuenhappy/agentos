"""Formula checks, information barriers and chapter tables. Run with python3 checks.py."""
import csv
from math import log, sqrt
from pathlib import Path
import unittest

import numpy as np
import baseline as b
import discovery as d


class Equations(unittest.TestCase):
    def test_online_score_and_frozen_readout(self):
        # Three observations in a single cell, followed by an independent multi-cell check.
        self.assertAlmostEqual(d.log_mass(np.array([1, 1, 0])), log(1/12))
        rng = np.random.default_rng(123)
        x = rng.integers(2, size=(48, b.D))
        y = x[:, 0] ^ x[:, 1]
        cells = x[:, 0] + 2*x[:, 1]
        n, s = np.zeros(4), np.zeros(4)
        score = 0.0
        for cell, outcome in zip(cells, y):
            p = (s[cell] + 1) / (n[cell] + 2)
            score += log(p if outcome else 1-p)
            n[cell] += 1
            s[cell] += outcome
        self.assertAlmostEqual(score, d.log_mass(y, cells))
        pair, table = b.fit([(0, 1), (0, 2), (3, 4), (1, 3)], x, y)
        self.assertEqual(pair, (0, 1))
        theta = np.log((s+1)/(n-s+1))
        np.testing.assert_allclose(table, 1/(1+np.exp(-theta)))

    def test_conditional_admission(self):
        def decide(wins, losses):
            old = np.zeros(40, dtype=int)
            new = old.copy()
            new[:wins+losses] = 1
            y = old.copy()
            y[:wins] = 1
            return d.gate(old, new, y)
        self.assertTrue(decide(10, 0))
        self.assertFalse(decide(7, 3))
        self.assertFalse(decide(0, 0))
        self.assertFalse(decide(0, 10))

    def test_singleton_or_constant_feedback(self):
        x = np.zeros((16, b.D), dtype=int)
        for ones in (0, 1, 15, 16):
            y = (np.arange(16) < ones).astype(int)
            np.testing.assert_array_equal(b.difference_scores(x, y), np.zeros(b.D))
            pairs = b.propose(x, y, np.arange(b.D)*1e-10, range(len(b.PAIRS)))
            self.assertEqual(len(set(pairs)), 4)


class Separation(unittest.TestCase):
    def test_stream_index(self):
        prior, priority, blocks, _ = d.generate(191000, .25)
        history = blocks[0]
        neighbors, x, y = d.index_history(prior, priority, history, 16)
        # Replace outcomes and inputs. Context-only addressing must be unchanged.
        ids2, _, _ = d.index_history(prior, priority, (1-history[0], 1-history[1]), 16)
        np.testing.assert_array_equal(neighbors, ids2)
        for i, ids in enumerate(neighbors):
            self.assertNotIn(i, ids)
            self.assertEqual(len(set(ids)), 4)
            kept = np.argsort(priority[i])[:16]
            original = np.column_stack((history[0][i, kept], history[1][i, kept]))
            actual = np.column_stack((x[i], y[i]))
            self.assertCountEqual(map(tuple, original), map(tuple, actual))

    def test_testing_cannot_change_admission_or_route_reward(self):
        prior, priority, blocks, truth = d.generate(191000, .25)
        neighbors, x, y = d.index_history(prior, priority, blocks[0], 16)
        for i in (0, 10, 20):
            ids = neighbors[i]
            q, pairs = d.discover(x[ids].reshape(-1, d.D), y[ids].reshape(-1, d.Q), 191000*d.A+i)
            later = [(a[i], z[i]) for a, z in blocks[1:]]
            def measure(seq, label):
                out, reward = d.evaluate(q, pairs, seq, label, False, True)
                return dict(zip(d.METRICS, out)), reward
            original, r = measure(later, truth[i])
            changed = later[:2] + [(1-a, 1-z) for a, z in later[2:]]
            altered, r2 = measure(changed, ((q+1) % d.Q, (0, 1)))
            self.assertEqual(r, r2)
            for metric in ("fitted", "committed", "protected_diff"):
                self.assertEqual(original[metric], altered[metric])


class PublishedTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        runs = Path(__file__).resolve().parent / "runs"
        with (runs / "worlds.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        cls.worlds = {k: np.array([float(row[k]) for row in rows]) for k in rows[0]}
        with (runs / "summary.csv").open(encoding="utf-8") as f:
            cls.stats = {r["metric"]: np.array([float(r[k]) for k in
                         ("mean", "population_sd", "sample_se")]) for r in csv.DictReader(f)}

    def test_all_summary_rows(self):
        np.testing.assert_array_equal(self.worlds["world"], np.arange(20))
        self.assertEqual(set(self.worlds) - {"world"}, set(self.stats))
        for k, values in self.stats.items():
            vec = self.worlds[k]
            np.testing.assert_allclose(values, [vec.mean(), vec.std(), vec.std(ddof=1)/sqrt(20)],
                                       atol=6e-11, rtol=0, err_msg=k)

    def test_admission_invariants(self):
        for name, *_ in d.SCENARIOS:
            vals = {k: self.worlds[name+"_"+k] for k in d.METRICS}
            self.assertTrue(np.all(vals["protected_diff"] == 0))
            np.testing.assert_allclose(vals["correct_commit"] + vals["bad_commit"],
                                       vals["committed"], atol=2e-12)
            for low, high in (("committed", "fitted"), ("correct_commit", "offered"),
                              ("offered", "question"), ("flip_revert", "committed")):
                self.assertTrue(np.all(vals[low] <= vals[high]))
        for cue in ("0.00", "0.15", "0.25"):
            pref = "route_"+cue+"_"
            np.testing.assert_allclose(self.worlds[pref+"reads"],
                                       16 + 48*self.worlds[pref+"peer_freq"])

    def test_chapter_values(self):
        def mean(k):
            return self.stats[k][0]
        for k, percent in [("base_0.25_0_acc", 94.01), ("base_0.25_1_acc", 54.60),
                           ("base_0.25_2_acc", 50.41), ("base_0.25_3_acc", 52.99),
                           ("k16_target_acc", 69.51), ("k32_target_acc", 87.43),
                           ("k64_target_acc", 93.43), ("k128_target_acc", 94.12),
                           ("k64_all_acc", 60.90), ("route_0.00_self", 70.28),
                           ("route_0.00_peer", 51.80), ("route_0.25_policy", 90.22)]:
            self.assertEqual(round(100*mean(k), 2), percent, k)
        for k, count in [("k64_question", 944), ("k64_offered", 938), ("k64_fitted", 941),
                         ("k64_committed", 925), ("k64_correct_commit", 925),
                         ("k64_stable_revert", 0), ("k64_flip_revert", 907),
                         ("no_cue_bad_commit", 2), ("null_fitted", 127), ("null_committed", 0)]:
            self.assertEqual(round(20*d.A*mean(k)), count, k)
        for first, second, change, se in [(32, 64, 6.01, .85), (64, 128, .69, .15)]:
            delta = self.worlds[f"k{second}_target_acc"] - self.worlds[f"k{first}_target_acc"]
            self.assertEqual(round(100*delta.mean(), 2), change)
            self.assertEqual(round(100*delta.std(ddof=1)/sqrt(20), 2), se)

    def test_one_world_from_seed(self):
        results = d.run_world(191000, next(s for s in d.SCENARIOS if s[0] == "k64"))
        for key, value in zip(d.METRICS, results):
            self.assertAlmostEqual(value, self.worlds["k64_"+key][0], places=10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
