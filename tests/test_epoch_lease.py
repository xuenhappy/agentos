from epoch_lease import Slot,chart,two_member
from itertools import permutations
import unittest


class LeaseTest(unittest.TestCase):
    def test_order(self):
        for bids in permutations([("C",5),("B",2),("A",2)]):
            s=Slot()
            self.assertEqual(s.grant(0,dict(bids)).owner,"A")
            self.assertIsNone(s.grant(1,{"B":1}))
            self.assertEqual(s.grant(3,{"B":1}).owner,"B")

    def test_fence(self):
        s=Slot(2)
        a=s.grant(0,{"A":0})
        self.assertTrue(s.report(1,a,"covered"))
        self.assertFalse(s.report(2,a,"covered"))
        b=s.grant(2,{"A":0})
        self.assertFalse(s.report(2,a,"released"))
        self.assertTrue(s.report(2,b,"released"))
        self.assertIsNone(s.live)
        with self.assertRaises(ValueError):
            s.advance(1)

    def test_chart(self):
        for scale in (.5,-2,2):
            v,v2,g,d,m,g2=chart(.8,scale,.1)
            self.assertAlmostEqual(v,v2)
            self.assertAlmostEqual(g,scale*d)
            self.assertAlmostEqual(g*scale,g2)
            self.assertAlmostEqual(m*scale**2,1)
        with self.assertRaises(ValueError):
            chart(.8,0)

    def test_field(self):
        self.assertEqual(two_member(1,4),[0,2,0,2,0])
        self.assertEqual(two_member(.75,3),[0,1.5,.75,1.125])
        self.assertEqual(two_member(.25,3),[0,.5,.75,.875])
