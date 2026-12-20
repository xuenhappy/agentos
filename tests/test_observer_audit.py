from itertools import product
from unittest import TestCase
from fractions import Fraction as F
from observer_audit import Record,audit,experiment

class Observer(TestCase):
    def test_examples(self):
        r=experiment()
        self.assertEqual(r['实际策略']['known_brier'],F(2,5))
        self.assertEqual(r['原配额']['cells'][0]['rate_bounds'],(F(3,10),F(7,10)))
        self.assertEqual(r['原配额且假设单调']['cells'][0]['rate_bounds'],(F(2,5),F(7,10)))
        self.assertEqual(r['合并']['known_ece'],0)
        self.assertEqual(r['分机身']['known_ece'],F(1,5))

    def test_counterfactual_bounds(self):
        # Each opportunity is an arbitrary binary pair (Y0,Y1) and a policy assignment.
        for six in product(range(2),repeat=9):
            triples=list(zip(six[::3],six[1::3],six[2::3]))
            records=[Record(str(i),'A',50,y1 if a else y0,bool(a))
                for i,(y0,y1,a) in enumerate(triples)]
            rate=F(sum(y0 for y0,_,_ in triples),3)
            monotone=all(y1<=y0 for y0,y1,_ in triples)
            for assume in ({True,False} if monotone else {False}):
                lo,hi=audit(records,baseline=True,monotone=assume)['cells'][0]['rate_bounds']
                self.assertTrue(lo<=rate<=hi)

    def test_zero_coverage(self):
        r=audit([Record("x","A",None,0),Record("y","A",100,None)])
        self.assertEqual(r['forecast_missing'],1)
        self.assertEqual(r['label_unavailable'],1)
        self.assertEqual(r['cells'][0]['bin_left'],90)
        self.assertIsNone(r['known_ece'])
        self.assertIsNone(audit([])['known_brier'])

    def test_validation(self):
        a=Record("same","A",50,1)
        with self.assertRaises(ValueError):audit([a,a])
        for y in [-1,101,True]:
            with self.assertRaises(ValueError):audit([Record("new","A",y,0)])
