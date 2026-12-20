import unittest
from itertools import product
from viable_review import viable,check_commitments,factorial,evaluate

class TestViability(unittest.TestCase):
    def test_predecessors(self):
        r=viable(6,[True]*3)
        self.assertEqual(r['values'],[list(range(k,7)) for k in (6,4,2,0)])
        self.assertEqual(r['policy'][0][6],"brief")
    def test_withdrawn(self):
        self.assertEqual(viable(6,[True,False,True])['values'][0],[])
    def test_policy(self):
        r=viable(6,[True]*3)
        for disturbances in product([0,1],repeat=3):
            x=6
            for i,w in enumerate(disturbances):
                x-={"brief":1,"full":2}[r['policy'][i][x]]+w
                self.assertIn(x,r["values"][i+1])
    def test_scores(self):
        self.assertEqual(factorial()["interaction"],24)
        self.assertEqual(factorial(30)["interaction"],-6)
        self.assertEqual(evaluate(True,True)["value"],54)
    def test_commitments(self):
        self.assertFalse(check_commitments({}))
        self.assertTrue(check_commitments(dict(pending="continue",forbidden="deny",changed="review")))
    def test_boundary(self):
        self.assertEqual(viable(0,[])["values"],[[0]])
        with self.assertRaises(ValueError): viable(2,[False],())
        with self.assertRaises(ValueError): evaluate(True,True,-1)

