import unittest
from social_pair import Order, Grant, decide, History, pressure, vigilance


class PairChecks(unittest.TestCase):
    def setUp(self):
        self.grants=[Grant("A","gate",frozenset(["open"]),0,20),
                     Grant("B","gate",frozenset(["close"]),0,10)]
        self.orders=[Order("A","gate","open",True,.15),
                     Order("B","gate","close",True,.1)]

    def test_conflict(self):
        for orders in (self.orders,self.orders[::-1]):
            self.assertEqual(decide(orders,self.grants,9)[0],"clarify")
            self.assertEqual(decide(orders,self.grants,10)[0],"open")
            self.assertEqual(decide(orders,self.grants,20)[0],"hold")

    def test_refusal(self):
        for o,why in ((Order("A","gate","open",True,.7),"risk"),
                      (Order("A","gate","open",False,.1),"unresolved"),
                      (Order("A","other","open",True,.1),"no_grant"),
                      (Order("A","gate","edit",True,.1),"unknown")):
            self.assertEqual(decide([o],self.grants,5),("hold",(why,)))

    def test_domains(self):
        nav=History()
        for success in [True]*9+[False]:
            nav=nav.update(success)
        self.assertEqual(nav,History(9,1))
        self.assertGreater(nav.trust(),History(1,9).trust())
        self.assertRaises(ValueError,nav.update,None)
        self.assertRaises(ValueError,nav.trust,n0=0)

    def test_people(self):
        self.assertIsNone(vigilance([]))
        self.assertEqual(vigilance([1,.5]),1)
        self.assertAlmostEqual(vigilance([.9]+[.1]*4),.93439)
        self.assertRaises(ValueError,vigilance,[1,-.1])
        z=pressure(0,1,1,2)
        self.assertAlmostEqual(z,pressure(pressure(0,1,.5,2),1,.5,2))
        self.assertLess(pressure(z,0,1,2),z)
