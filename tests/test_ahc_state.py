import unittest
from math import exp
from ahc_state import Sample,step,requests,distance_loss,TH,AR


class AHCTests(unittest.TestCase):
    def test_exact_step(self):
        d=(1,)*8
        one=step(Sample(),2,d,edges=())
        two=step(step(Sample(),.2,d,edges=()),2,d,edges=())
        for x,y in zip(one.a,two.a):
            self.assertAlmostEqual(x,y)
        self.assertAlmostEqual(one.a[TH],1-exp(-2))
        self.assertTrue(one.alert)
        at5=step(one,5,(0,)*8)
        at6=step(one,6,(0,)*8)
        self.assertTrue(at5.alert)
        self.assertFalse(at6.alert)
        self.assertAlmostEqual(at5.a[TH],(1-exp(-2))*exp(-.75))

    def test_no_current_feedback(self):
        d=(0,1,0,0,0,0,0,0)
        s=step(Sample(),1,d)
        self.assertEqual(s.a[AR],0)
        s=step(s,2,d)
        self.assertGreater(s.a[AR],0)
        self.assertEqual(set(requests(s)),
                         {"alert","readiness","verification","investment"})

    def test_validation(self):
        d=(.5,)*8
        self.assertAlmostEqual(distance_loss(d,[(0.,.4)]*8),.08)
        for cfg in (dict(on=.3),dict(rise=(0,)*8),dict(edges=[(8,1,1.)])):
            self.assertRaises(ValueError,step,Sample(),1,d,**cfg)
        for t in (0,-1,float('nan')):
            self.assertRaises(ValueError,step,Sample(),t,d)
        self.assertRaises(ValueError,step,Sample(),1,(float('nan'),)*8)
