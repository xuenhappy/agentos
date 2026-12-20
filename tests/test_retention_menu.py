from itertools import product
from math import inf,nan
import unittest
from retention_menu import RECORDS,Mode,access,choose,demo

class RetentionTests(unittest.TestCase):
    def test_steps(self):
        for x,d,u in product([0,.25,1],[0,.02,1],[0,.4,2]):
            y=access(x,d,u,2)
            self.assertTrue(0<=y<=1)
            self.assertAlmostEqual(y,access(access(x,d,u,.75),d,u,1.25))
        self.assertEqual(demo()['access'],[.25,.4375])
    def test_input(self):
        for val in (inf,nan,-.1):
            with self.assertRaises(ValueError): access(1,val,0,1)
        with self.assertRaises(ValueError): access(2,0,0,0)
    def test_bruteforce(self):
        for budget in range(9):
            values=[sum(x.value for x in p) for p in product(*(r[2] for r in RECORDS))
                    if all(x.fidelity>=r[1] for r,x in zip(RECORDS,p))
                    and sum(x.cost for x in p)<=budget]
            result=choose(RECORDS,budget)
            self.assertEqual(result and result["value"],max(values,default=None))
    def test_reconstruct(self):
        self.assertEqual(choose(RECORDS,6)["choices"],
            [("incident","full"),("routine","brief"),("repair","full")])
        self.assertIsNone(choose(RECORDS,2))
    def test_invalid(self):
        with self.assertRaises(ValueError): choose(RECORDS*2,5)
        with self.assertRaises(ValueError): choose([("a",0,[Mode("x",-1,0,0)])],0)
        with self.assertRaises(ValueError): choose([],False)
    def test_mandatory_loss(self):
        self.assertEqual(choose([("a",10,[Mode("save",1,-2,10)])],1)["value"],-2)
        self.assertEqual(choose([],2)["value"],0)

