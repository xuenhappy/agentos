import unittest
from kernel import residual
from stability_window import run,summarize,first_crossing


class StabilityChecks(unittest.TestCase):
    def test_delay(self):
        for d in range(4):
            self.assertEqual(run(1.1,d,25)[0],residual(1.1,d))
        self.assertAlmostEqual(first_crossing(0),2)
        self.assertAlmostEqual(first_crossing(1),1)
        self.assertAlmostEqual(first_crossing(2),.61803398875)

    def test_time(self):
        m=summarize([1,.01,.01,.01,-.2,0,0,0],dwell=3)
        self.assertEqual((m.entry,m.dwell_start,m.settling,m.flips),(1,1,5,1))
        self.assertIsNone(summarize([1,1,0],dwell=2).settling)
        self.assertAlmostEqual(m.reverse,.15)

    def test_cap(self):
        x,c=run(1.1,1,bound=1.)
        m=summarize(x,c,bound=1.)
        self.assertGreater(c,0)
        self.assertEqual(m.peak,1)
        self.assertGreater(m.fraction,0)
        self.assertIsNone(m.settling)

    def test_invalid(self):
        self.assertRaises(ValueError,run,0,-1)
        self.assertRaises(ValueError,run,1,2,bound=.5)
        self.assertRaises(ValueError,summarize,[0,float('nan')])
