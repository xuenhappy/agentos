from math import log,exp
import unittest
from joint_episode import Bin, time_loss, interval_loss, fit_shared, match, speed_test


class JointExperiment(unittest.TestCase):
    def test_gradient(self):
        b=(Bin(2,(1,)),)
        x=log(.2)
        delta=1e-6
        loss,g=time_loss(((x,),),b)
        a=time_loss(((x+delta,),),b)[0]
        c=time_loss(((x-delta,),),b)[0]
        self.assertAlmostEqual(g[0][0],(a-c)/(2*delta))
        self.assertAlmostEqual(loss,.4-log(.2))
        self.assertAlmostEqual(interval_loss(1e-12),-log(1e-12),places=9)

    def test_fit(self):
        r,h=fit_shared((Bin(1,(1,)),Bin(3,(0,))),steps=80)
        self.assertAlmostEqual(r[0],.25,places=6)
        self.assertTrue(all(a>=b-1e-12 for a,b in zip(h,h[1:])))

    def test_cover(self):
        r=match([("x",1,5),("x",2,3),("y",1,4)],
                [("x",2,True),("x",4,True),("y",4,True),("x",3,False)])
        self.assertEqual(r,([(1,0),(0,1)],.5,2/3))
        self.assertEqual(match([],[]),([],None,None))
        with self.assertRaises(ValueError):
            match([("x",2,2)],[])

    def test_rates(self):
        for n in (5,10):
            self.assertAlmostEqual(speed_test(n),1-exp(-2))
        self.assertAlmostEqual(speed_test(5,False),1-exp(-1))

    def test_bounds(self):
        with self.assertRaises(ValueError):
            time_loss(((1.,),),(Bin(0,(1,)),))
        with self.assertRaises(ValueError):
            time_loss(((float("nan"),),),(Bin(1,(1,)),))
