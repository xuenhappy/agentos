import unittest
from consolidation_check import audit, sample, Frame, exponential_minimum, sampled_gate, hold_step

class ConsolidationTests(unittest.TestCase):
    def test_study(self):
        s=audit(sample(),sample("new"),.05)
        self.assertFalse(s["accept"])
        self.assertEqual(s["strata"]["dry"]["delta"],.0625)
        self.assertEqual(s,audit(sample(repeats=10),sample("new"),.05))
        self.assertTrue(audit(sample(same=True),sample("new",same=True))["accept"])
        self.assertFalse(audit(sample(same=True),sample("new",same=True),saving=0)["accept"])
    def test_group(self):
        for a in [sample(),[],sample("b")[:4],sample("b")[:-3]]:
            with self.assertRaises(ValueError):
                audit(sample(),a)
        with self.assertRaises(ValueError):
            audit(sample()+[Frame("traindry0","dry",1)],sample("b"))
    def test_gate(self):
        self.assertIsNone(exponential_minimum(.2,.5,.5,0))
        self.assertEqual(exponential_minimum(.5,.5,.5,0),0)
        self.assertEqual(exponential_minimum(.5,.5,.5,2),"zero_decay")
        for p,a,b,t in [(.8,.6,.5,6),(.9,.2,.8,5)]:
            h=exponential_minimum(p,a,b,t)
            self.assertAlmostEqual(p*2**(-t/h), max(a,p*b))
    def test_sampling(self):
        x=[(0,.8),(2,.8)]
        self.assertFalse(sampled_gate(x,.6,.5)["certified"])
        self.assertTrue(sampled_gate(x,.6,.5,.1)["certified"])
        self.assertFalse(sampled_gate(x,.6,.5,.3)["certified"])
        self.assertFalse(sampled_gate([(0,.8),(1,.5),(2,.8)],.6,.5)["sample_pass"])
    def test_bad_input(self):
        for x in [[(0,.8),(1,.2)],[(1,.5)],[(0,.8),(0,.8)],[]]:
            with self.assertRaises(ValueError): sampled_gate(x,.5,.5,.1)
        with self.assertRaises(ValueError):hold_step(1,1,-1,2)
    def test_hold(self):
        for t in (0,1e-9,1,100):
            self.assertAlmostEqual(hold_step(hold_step(.8,.1,t,1),.1,t,1),
                                   hold_step(.8,.1,2*t,1))

