from itertools import permutations
import unittest
from triad_tick import X,step,demo,views

class TestTriadTick(unittest.TestCase):
    def test_permutations(self):
        s=X(h=2,e=(3,),theta=1)
        for p in permutations("WMC"):
            self.assertEqual(step(s,4,order=p),step(s,4))
    def test_before(self):
        s,r=step(X(),4,("emit",))
        self.assertEqual((s.h,s.e,r["output"]),(2,(0,),2))
        self.assertEqual(set(views(s)),{"CW","WC","MW","WM","CM","MC"})
    def test_conflict(self):
        s,r=step(X(),3,("resume","emit","pause"))
        self.assertTrue(s.paused)
        self.assertIsNone(r["output"])
        t,r=step(s,2,("resume",))
        self.assertEqual((t.h,t.e,t.paused),(2,(),False))
    def test_budget(self):
        s,r=step(X(quota=2),4,("emit",))
        self.assertEqual((s.h,r["charge"],r["output"]),(0,0,None))
    def test_bad(self):
        for x in (X(e=(1,2,3,4)),X(gain=0),X(h=14),X(theta=-3)):
            with self.assertRaises(ValueError): step(x,0)
        with self.assertRaises(ValueError): step(X(),9)
        with self.assertRaises(ValueError): step(X(),0,order="CWW")
    def test_trajectories(self):
        runs=demo()
        self.assertEqual([x["state"]["h"] for x in runs[0]],[2,4,2,2,1,0,0,0])
        self.assertEqual([x["state"]["h"] for x in runs[1]],[2,4,2,2,1,0,1,1])
        for s in (X(h=-12,e=(-12,-2,0)),X(h=12),X()):
            for j in range(30): s,_=step(s,(j%9)-4)
            self.assertLessEqual(len(s.e),3)

