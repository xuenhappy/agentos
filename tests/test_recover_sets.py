from fractions import Fraction as F
from unittest import TestCase
from itertools import product
import json
from pathlib import Path
import recover_sets as r

class Checks(TestCase):
    def test_limits(self):
        for cap,a,s in product(range(2,12),range(7),range(8)):
            t=r.queue_table(cap,a,s)
            rank,policy=r.robust_layers(t,range(cap+1),range(3))
            for q in range(cap+1):
                want=0 if q<=2 else None if s<=a else (q-2+s-a-1)//(s-a)
                self.assertEqual(rank.get(q),want)
                if want:
                    self.assertEqual(1+max(rank[y] for y in t[q][policy[q]]),want)
            self.assertEqual(r.keeping(t,range(3))==set(range(3)),s>=a)
    def test_quantifiers(self):
        t={0:{'stay':[0]},1:{'a':[0,2],'b':[2,0]},2:{}}
        self.assertEqual(r.robust_layers(t,[0,1],[0]),({0:0},{}))
        t[1]['c']=[0]
        self.assertEqual(r.robust_layers(t,[0,1],[0])[1],{1:'c'})
    def test_empty_unknown(self):
        for t in ({0:{'u':[]}}, {0:{'u':[1]}}):
            with self.assertRaises(ValueError):r.robust_layers(t,[0],[])
        with self.assertRaises(ValueError):r.robust_layers({0:{}},[],[0])
    def test_boundary(self):
        self.assertEqual(r.withheld(2,4,6,F(7,20)),2)
        self.assertIsNone(r.withheld(2,4,1,F(7,20)))
        self.assertEqual(r.withheld(7,20,0,F(7,20)),0)
        self.assertEqual(list(r.relay([7,8,7,8,7,8,6,5,6])),[0,1,1,1,1,1,1,0,0])
        self.assertEqual(r.lag(F(6,5),1)[12],F('1.269568'))
    def test_replay(self):
        expected=json.loads((Path(__file__).parents[1]/'examples/recover_sets.json').read_text())
        self.assertEqual(json.loads(json.dumps(r.demo())),expected)
