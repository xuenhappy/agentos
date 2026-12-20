import unittest, json
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from frontier import Policy,frontier,candidates,run,effects,traces
from kernel import recovery

class FrontierTests(unittest.TestCase):
    def test_text(self):
        r=run()
        a,b,c=map(lambda row:set(row['solved']),r['fixed'])
        self.assertTrue(a < b)
        self.assertEqual(b-c,{'period'})
        self.assertEqual(c-b,{'terrain'})
        self.assertEqual(*[i['solved'] for i in r['extra_compute']])
        self.assertEqual(r['averages'],[75.75,78.75,88.25])
        self.assertEqual(r['adaptation'],[5,-0.4])
        self.assertEqual(r['first_in_band'],2)
        self.assertEqual(r['stable_then_confirmed'],[4,6])
        self.assertEqual(r['change_with_components'],[-0.7,0.5,-1.2])
        self.assertEqual(r['taskwise_vs_one_model'],[100,50])
        self.assertIsNone(recovery([-90,-45,-18,-32,-16,-13],-20,3))
        self.assertEqual(traces(),(F(1,10)*F(9,10)**9,1-F(9,10)**10))
    def test_monotonicity(self):
        for choices in candidates():
            for c,t,q in product(range(10),range(7),range(0,100,5)):
                def solved(i,j,k):
                    return set(frontier(choices,(i,j),k)['solved'])
                s=solved(c,t,q)
                self.assertTrue(s<=solved(c+1,t,q))
                self.assertTrue(s<=solved(c,t+1,q))
                self.assertTrue(s>=solved(c,t,q+1))
    def test_feasible_zero_not_missing(self):
        zero=Policy('sign','free',0,0,0)
        f=frontier([zero],(0,0),0)
        self.assertEqual(f['quality'],[0,None,None,None])
        self.assertEqual(f['solved'],['sign'])
    def test_error_paths(self):
        row=candidates()[0][0]
        for choices in [[row,row],[Policy('sign','x',900,-1,50)],[Policy('ghost','x',1,2,10)]]:
            with self.assertRaises(ValueError):
                frontier(choices)
        with self.assertRaises(ValueError):
            effects([1],[1],[F(1,2)],[F(1)])
    def test_tie_and_deadline(self):
        rows=candidates()[1]+[Policy('period','aaa',1,1,81)]
        f=frontier(rows)
        self.assertEqual(f['witness'][1],'aaa')
        self.assertEqual(frontier(reversed(rows)),f)
    def test_replay(self):
        self.assertEqual(run(),json.loads((Path(__file__).resolve().parents[1]/'examples/frontier.json').read_text()))
