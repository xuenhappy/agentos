import unittest
from dataclasses import replace
from phase_permit import BASE,gates,fixture,worth,Registry

class PermitTests(unittest.TestCase):
    def test_gates(self):
        self.assertTrue(all(gates(replace(BASE,value=13),2).values()))
        self.assertFalse(gates(replace(BASE,ivhl=False),2)["time"])
        self.assertFalse(gates(replace(BASE,ivhl=None,other_time=False),2)["time"])
        self.assertFalse(gates(replace(BASE,independent=False),2)["evidence"])
    def test_boundary(self):
        r=fixture()
        self.assertTrue(r.check("T1",BASE.domain,11))
        self.assertFalse(r.check("T1",BASE.domain,12))
        with self.assertRaises(ValueError): r.check("T1",BASE.domain,11)
    def test_graph(self):
        r=fixture()
        self.assertEqual(r.invalidate("S1",3),["L1","R1","S1","T1"])
        self.assertEqual(r.invalidate("S1",4),[])
        self.assertTrue(r.check("U1",BASE.domain,5))
        self.assertFalse(r.check("T1",BASE.domain,5))
        self.assertEqual(r.commit(replace(BASE,key="S2",verified=5),5,r.epoch),[])
        self.assertFalse(r.check("T1",BASE.domain,6))
    def test_atomic(self):
        r=fixture()
        old=r.epoch
        r.invalidate("L1",4)
        with self.assertRaises(ValueError):
            r.commit(replace(BASE,key="Z1"),4,old)
        ep=r.epoch
        errors=r.commit(replace(BASE,key="Z1",parents=("L1",),value=12,late=7),4,ep)
        self.assertEqual(errors,["time","value","parent"])
        self.assertEqual(ep,r.epoch)
        self.assertNotIn("Z1",r.active)
    def test_parents(self):
        r=Registry()
        r.commit(replace(BASE,until=4),2,0)
        r.commit(replace(BASE,key="A",parents=("S1",)),2,1)
        self.assertFalse(r.check("A",BASE.domain,4))
        self.assertFalse(r.check("A",("body-B","wet"),4))
    def test_worth(self):
        self.assertTrue(worth(7,0,0,True))
        self.assertFalse(worth(6,3,2))
        self.assertTrue(worth(7,4,2))
    def test_bad(self):
        for c in [replace(BASE,late=11),replace(BASE,costs=(0,)),replace(BASE,role=1),
                  replace(BASE,support=("a","a")),replace(BASE,until=1)]:
            with self.assertRaises(ValueError):gates(c,2)

