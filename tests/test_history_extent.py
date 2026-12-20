import unittest
from history_extent import BINS,RULES,coverage,demo,least_cost

class ExtentTests(unittest.TestCase):
    def test_values(self):
        a=coverage(BINS,12,8)
        self.assertEqual(a["days"],[5,6])
        self.assertEqual(a["weighted"],[9,10])
        self.assertEqual(a["mass"],16)
        self.assertEqual(a["prefix"],2)
    def test_split(self):
        for floor in range(11):
            bins=[(i,i+1,w,g) for a,b,w,g in BINS for i in range(a,b)]
            self.assertEqual(coverage(bins,12,floor),coverage(BINS,12,floor))
    def test_monotone(self):
        for f in range(10):
            for key in ["days","weighted"]:
                for left,right in zip(coverage(BINS,12,f)[key],coverage(BINS,12,f+1)[key]):
                    self.assertGreaterEqual(left,right)
    def test_holes(self):
        for rows in [BINS[1:],BINS[:-1],BINS[:1]+BINS,[(0,12,0,1)],[(0,12,1,-1)]]:
            with self.assertRaises(ValueError):
                coverage(rows,12,8)
    def test_portfolio(self):
        a=demo()
        self.assertEqual(a["relaxed"][2],("G",))
        self.assertEqual(a["strict"][2],("L","R"))
        self.assertEqual(a["extended"][2],("H","R"))
    def test_contract(self):
        self.assertIsNone(least_cost(RULES,"z",(5,)*5))
        self.assertEqual(least_cost(RULES,"",(0,)*5)[0],0)
        with self.assertRaises(ValueError):least_cost(RULES*2,"a",(1,)*5)
        with self.assertRaises(ValueError):least_cost([],"",(1,)*4)

