import unittest
from itertools import product

from door_fibers import ACTIONS, STATES, check, door


class DoorTest(unittest.TestCase):
    def test_counterexample(self):
        r = check(STATES, ACTIONS, {x: x[0] for x in STATES}, door())
        self.assertEqual(r.status, "conflict")
        self.assertEqual(r.witness, ((0, 1), (0, 0), "open", ("reject", 0), ("ok", 1)))

    def test_equivalence_to_pairwise_definition(self):
        t = door()
        for labels in product(range(3), repeat=3):
            p = dict(zip(STATES, labels))
            def result(x, u):
                obs, y = t[x, u]
                return obs, p[y]
            ok = all(result(x,u) == result(y,u)
                     for x,y,u in product(STATES, STATES, ACTIONS) if p[x] == p[y])
            r = check(STATES, ACTIONS, p, t)
            self.assertEqual(ok, r.status == "pass")
            if ok:
                self.assertEqual(len(r.coarse), 2 * len(set(labels)))

    def test_missing_is_not_rejection(self):
        t = door()
        del t[((1, 0), "unlock")]
        p = {x:x for x in STATES}
        self.assertEqual(check(STATES, ACTIONS, p, t).status, "unknown")
        self.assertEqual(check(STATES, ACTIONS, p, door(), 5).status, "unknown")
        self.assertEqual(check(STATES, ACTIONS, p, door(), 6).status, "pass")

    def test_observations_are_not_dropped(self):
        t = {(x, "wait"): ("ok", x) for x in STATES}
        p = {x:0 for x in STATES}
        self.assertEqual(check(STATES, ["wait"], p, t).status, "pass")
        t[STATES[-1], "wait"] = ("timeout", STATES[-1])
        self.assertEqual(check(STATES, ["wait"], p, t).status, "conflict")

    def test_domain(self):
        t = door()
        t[STATES[0], "open"] = ("ok", (1, 1))
        p = {x:x for x in STATES}
        self.assertEqual(check(STATES, ACTIONS, p, t).status, "unknown")
        self.assertEqual(check(STATES, ACTIONS, {}, door()).status, "unknown")
        with self.assertRaises(ValueError):
            check(STATES, ACTIONS, p, door(), -1)


if __name__ == "__main__":
    unittest.main()
