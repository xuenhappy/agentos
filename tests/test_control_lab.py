from math import log,isclose,inf,nan
import random,unittest
import control_lab as c

class ControlLab(unittest.TestCase):
    def test_response(self):
        for x,y in zip(c.pulse(3),[.1,.5,.3,.6,.35,.625,.3625]):
            self.assertAlmostEqual(x,y)
        for k in range(51):
            a=k/50
            self.assertAlmostEqual(c.step(a,.7,2.5,.6),c.step(c.step(a,.7,.3,.6),.7,2.2,.6))
            for j in range(51):
                self.assertTrue(a<=c.risk(a,j/50)<=1)
    def test_temperature(self):
        self.assertEqual(c.temperature([2,2,3],0),[.5,.5,0])
        rng=random.Random(162)
        for i in range(256):
            v=[rng.randint(-20,20) for _ in range(7)]
            a=c.temperature(v,.7)
            self.assertEqual(a,c.temperature([x+4000 for x in v],.7))
            self.assertAlmostEqual(sum(a),1)
            self.assertLessEqual(c.entropy(a),c.entropy(c.temperature(v,1.3))+1e-13)
    def test_margin(self):
        self.assertIsNone(c.first_delay(1,1))
        self.assertAlmostEqual(c.first_delay(1,2),1.209199576,places=8)
    def test_paths(self):
        self.assertEqual(c.plan([0,40,52,150,300],cap=121)['depth'],3)
        self.assertIsNone(c.plan([1,1,80],required=2,cap=12))
        self.assertEqual(list(c.depth_options(1,10,1,0,3,4)),[(0,1,1),(1,2,2),(2,3,3)])
        for b in range(5):
            for d in range(8):
                out=list(c.depth_options(b,d,1,0,10**8,10**8))
                self.assertEqual(out[-1][1],sum(b**j for j in range(d+1)))
    def test_invalid(self):
        for x in [-1,nan,inf]:
            with self.assertRaises(ValueError):c.step(.2,.5,x,1)
            with self.assertRaises(ValueError):c.temperature([0],x)
