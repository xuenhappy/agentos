import unittest
from paired_drift import Version as V, approve, train, contrasts


class PairedDrift(unittest.TestCase):
    def test_alternating(self):
        self.assertAlmostEqual(train()[-1], -1.4**4)
        self.assertAlmostEqual(train(actors="B")[-1], -.2**4)

    def test_matrix(self):
        rows = contrasts(V(), V(A=1.25, B=.8), 1)
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[1, 1, 1], 0)
        self.assertAlmostEqual(rows[0, 1, 1]-rows[0, 1, 0]-rows[0, 0, 1]+rows[0, 0, 0], -.05)

    def test_gate(self):
        check = lambda new, budget=.3, g=.8, **kw: approve(V(), new, "B", budget, .8, g, **kw)
        v = V(B=1.25)
        self.assertEqual(check(v), "accept")
        self.assertEqual(check(v, g=1), "anchor")
        self.assertEqual(check(v, budget=.2), "budget")
        self.assertEqual(check(v, observed=False), "pending")
        self.assertEqual(check(V(K=1.2, B=1.25)), "scope")
        self.assertEqual(check(V(B=float('nan'))), "invalid")
