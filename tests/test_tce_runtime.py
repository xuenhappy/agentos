import unittest
from math import fsum
from tce_runtime import Reading, softmax, project_activity, suggest, revise


class TCEChecks(unittest.TestCase):
    def test_soft(self):
        self.assertEqual(softmax((1000,1000),.1),(.5,.5))
        self.assertGreater(softmax((2,1,0),.5)[0],softmax((2,1,0),2)[0])
        self.assertRaises(ValueError,softmax,[2],0)

    def test_activity(self):
        p=project_activity((.95,.8,.35),1.5)
        self.assertAlmostEqual(fsum(p),1.5)
        for a,b in zip(p,(.75,.60,.15)):
            self.assertAlmostEqual(a,b)
        for x,y in zip(project_activity((2.,1.,-1.),1),(1,0,0)):
            self.assertAlmostEqual(x,y)
        self.assertEqual(project_activity((.5,),0),(0,))
        self.assertRaises(ValueError,project_activity,[1],-1)

    def test_slew(self):
        t,d=suggest(Reading(.5,.2,.8,.5,.8,.4,.2))
        self.assertAlmostEqual(t,1.)
        self.assertAlmostEqual(d,4.6)
        self.assertAlmostEqual(revise(.7,t,.1,1,.2,1.4)[0],.8)
        self.assertEqual(revise(.7,t,.1,1,.2,.45),(.45,'hard_override'))
        self.assertEqual(revise(.3,.8,.1,0,.2,1),(.3,'limited'))
        self.assertRaises(LookupError,revise,.7,t,.1,1,.9,.2)
        self.assertRaises(ValueError,revise,.7,float("nan"),.1,1,.2,1)
