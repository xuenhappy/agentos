import unittest
from shared_field import local, deficit, potential, DEMO, Source


class SharedFieldTest(unittest.TestCase):
    def test_values(self):
        self.assertEqual(local(1,DEMO),(1.,(.5,.5),(.5,.5)))
        self.assertEqual(local(3,DEMO),(1.,(1.,0.),(1.,0.)))
        self.assertEqual(local(8,DEMO),(0.,None,None))
        self.assertIsNone(deficit((1,),None))

    def test_sources(self):
        self.assertEqual(local(1,DEMO,visible={"A"})[1],(.5,0.))
        self.assertEqual(local(1,[Source("A",1,(1,),4)])[0],0.)
        with self.assertRaises(ValueError):
            local(2,DEMO+DEMO)
        with self.assertRaises(ValueError):
            local(2,[Source("A",1,(1,),-1)])

    def test_gradient(self):
        v,x,z=potential(2,.1)
        self.assertAlmostEqual(v,.68)
        d=1e-6
        self.assertAlmostEqual(x,(potential(2-d,.1)[0]-potential(2+d,.1)[0])/(2*d))
        self.assertAlmostEqual(z,(potential(2,.1-d)[0]-potential(2,.1+d)[0])/(2*d))
        self.assertLess(potential(2+.25*x,.1+.25*z)[0],v)

    def test_transport(self):
        from shared_field import transport
        self.assertEqual(transport((4,3,1),(2,1),(1,0)),(3,3,2))
        with self.assertRaises(ValueError):
            transport((4,3,1),(2,2),(2,0))
