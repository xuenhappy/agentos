from fractions import Fraction as Q
import unittest
from hypercredit import route
from kernel import credit

class TestHypercredit(unittest.TestCase):
    def test_chapter_share(self):
        ledger = route({"result":9},
                       {"result":{"retrieval":Q(2,3), "route":Q(1,3)}},
                       {"retrieval":{"notice":Q(1,2), "index":Q(1,3), "limit":Q(1,6)},
                        "route":{"index":Q(1,3), "action":Q(2,3)}})
        self.assertEqual(ledger, ({"notice":3,"index":3,"limit":1,"action":2},{},{}))

    def test_reserve(self):
        ledger = route({"x":12,"y":1},{"x":{"join":Q(2,3)}},
                       {"join":{"i":Q(1,4),"j":Q(1,2)}})
        self.assertEqual(ledger, ({"i":2,"j":4},{"x":4,"y":1},{"join":2}))
        self.assertEqual(sum(sum(row.values()) for row in ledger),13)

    def test_invalid(self):
        for row in [{"a":1,"b":Q(1,3)},{"a":-1},{"a":0.5},{"a":True}]:
            with self.assertRaises(ValueError):
                route({"x":0},{"x":row},{})
            with self.assertRaises(ValueError):
                route({}, {}, {"unused":row})

    def test_cycle(self):
        p={"a":{"u":1},"b":{"v":1}}
        q={"u":{"b":1},"v":{"a":1}}
        ledger=route({"a":7},p,q)
        self.assertEqual(ledger.paid,{"b":7})
        self.assertEqual(route(ledger.paid,p,q).paid,{"a":7})

    def test_delay(self):
        rows=[("first","percept",1),("second","action",3)]
        for t in [4,24]:
            paid,left=credit(rows*2,t,9,2)
            self.assertAlmostEqual(paid["percept"],3)
            self.assertAlmostEqual(paid["action"],6)
            self.assertEqual(left,0)
        self.assertEqual(credit([],4,9,2),({},9))
        with self.assertRaises(ValueError):
            credit(rows+[("first","action",1)],4,9,2)
