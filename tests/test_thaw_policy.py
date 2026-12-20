import unittest
from thaw_policy import Regulator, replay, contrast


class ThawPolicyTest(unittest.TestCase):
    def test_hold_interrupt(self):
        g=Regulator()
        self.assertTrue(g.update(0,.70))
        self.assertTrue(g.update(1,.39))
        self.assertFalse(g.update(3,.40))
        self.assertTrue(g.update(4,.1,True))
        with self.assertRaises(ValueError):
            g.update(4,.9)

    def test_replay(self):
        c=(3,3,2,1,3,3,3,3)
        for mode in (True,False):
            tr,r=replay(mode,c)
            self.assertEqual(tr[-1][0],(0,0,0))
            self.assertEqual(r["total_cost"],12)
            self.assertTrue(all(row[-1]<=n for row,n in zip(tr,c)))
        self.assertLess(replay(True,c)[1]["start"],replay(False,c)[1]["start"])

    def test_stall(self):
        self.assertTrue(replay(True,(0,0,0))[1]["censored"])
        with self.assertRaises(ValueError):
            replay(True,(3,-1))
        with self.assertRaises(ValueError):
            Regulator(enter=.5,leave=.5)

    def test_interaction(self):
        self.assertEqual(contrast(40,53,48,68),7)
        with self.assertRaises(ValueError):
            contrast(1,2,3,float("nan"))
