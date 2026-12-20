import unittest
from math import exp
from spc_estimator import fit, observe, bayes, calibration


class SPCChecks(unittest.TestCase):
    def setUp(self):
        self.ref = fit("A",[("A",True,4)]*5+[("B",True,40),("A",False,32)])

    def test_history(self):
        self.assertEqual((self.ref.center,self.ref.width,self.ref.count),(4,1,5))
        with self.assertRaises(LookupError):
            fit("A",[("A",False,0)]*50)
        with self.assertRaises(ValueError):
            fit("A",[("A",True,float('nan'))]*5)

    def test_grid(self):
        def sample(values):
            return observe(self.ref, "A", values, 3, 3, 2)
        self.assertEqual(sample([(0,1)]),(None,3,0))
        self.assertEqual(sample([(3,None)]),(None,None,0))
        z,age,w = sample([(1,7),(2,8),(3,None)])
        self.assertEqual((z,age),(3.5,1))
        self.assertAlmostEqual(w,2/3*exp(-.5))
        for invalid in ([(4,0)],[(1,0),(1,0)],[(1,float("nan"))]):
            with self.assertRaises(ValueError):
                sample(invalid)

    def test_probability(self):
        self.assertAlmostEqual(bayes(.2,.1,.8,.82,.06),.1968/.2424)
        self.assertAlmostEqual(bayes(.2,.1,.8,1,1),.24)
        with self.assertRaises(LookupError):
            bayes(.2,.1,.8,0,0)
        g,e=calibration([(.2,0)]*3+[(.8,1)]*4+[(.8,0)]*3)
        self.assertAlmostEqual(e,.22)
        self.assertEqual(calibration([(1,1),(0,0)])[1],0)
        self.assertRaises(LookupError, calibration, [])
