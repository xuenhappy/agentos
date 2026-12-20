import unittest,random,json
from pathlib import Path
from itertools import permutations,product
import compare as m

class Comparison(unittest.TestCase):
    def test_match_all_3x3_graphs(self):
        for bits in range(1<<9):
            cap={b:{p for p in range(3) if bits & (1<<(b*3+p))} for b in range(3)}
            truth=any(all(i in cap[seq[i]] for i in range(3)) for seq in permutations(range(3)))
            ans=m.assign(range(3),cap)
            self.assertEqual(ans is not None,truth)
            if truth:
                self.assertEqual(set(ans.values()),set(range(3)))
                self.assertTrue(all(p in cap[b] for p,b in ans.items()))
    def test_renaming(self):
        f={'one':{'seal'},'two':{'wheel'}}
        a=m.assign(['seal','wheel'],f)
        rename={'one':'two','two':'one'}
        result=m.assign(['seal','wheel'],{rename[k]:v for k,v in f.items()})
        self.assertEqual(result,{k:rename[v] for k,v in a.items()})
        self.assertIsNone(m.assign(['seal','wheel'],{'A':{'seal','wheel'}}))
    def test_routes(self):
        self.assertEqual(m.route(m.EDITS,'single','paired')[0],7)
        self.assertEqual(m.route(m.EDITS,'single','paired',['transfer'])[0],4)
        self.assertIsNone(m.route(m.EDITS,'paired','single'))
        with self.assertRaises(ValueError):m.route([('a','b',-1,None)],'a','b')
    def test_witness(self):
        a,b=m.versioned(True),m.versioned(False)
        self.assertEqual(m.distinguish(a,b,0,0),['inspect','release'])
        self.assertIsNone(m.distinguish(a,a,0,0))
        self.assertEqual(m.distinguish(a,b,0,1),[])
        self.assertEqual(m.bisim(m.as_relation(a),m.as_relation(b))[1],[3,2,0])
    def test_nondeterminism(self):
        a=({'s':0,'t':1},{'s':{('go','t')}})
        b=({'s':0,'t':1,'u':2},{'s':{('go','t'),('go','u')}})
        self.assertNotIn(('s','s'),m.bisim(a,b)[0])
        self.assertNotIn(('s','s'),m.bisim(b,a)[0])
    def test_random_product_vs_bisim(self):
        rng=random.Random(333)
        def create():
            return ({i:rng.randrange(2) for i in range(4)},
                    {i:{a:rng.randrange(4) for a in 'ab' if rng.random()<.8} for i in range(4)})
        for _ in range(120):
            a,b=create(),create()
            rel,_=m.bisim(m.as_relation(a),m.as_relation(b))
            for x,y in product(range(4),repeat=2):
                word=m.distinguish(a,b,x,y)
                self.assertEqual(word is None,(x,y) in rel)
                if word is not None:
                    def run(mach,z,w):
                        for op in w:
                            if op not in mach[1][z]:return 'disabled'
                            z=mach[1][z][op]
                        return mach[0][z]
                    self.assertNotEqual(run(a,x,word),run(b,y,word))
                    for n in range(min(len(word),5)):
                        for w in product('ab',repeat=n):
                            self.assertEqual(run(a,x,w),run(b,y,w))
    def test_missing(self):
        self.assertIsNone(m.weighted({'a':None,'b':1},{'a':.2,'b':.8}))
        self.assertEqual(m.weighted({'a':0,'b':1},{'a':.2,'b':.8}),.8)
        with self.assertRaises(ValueError):m.weighted({'a':1},{'a':.2})
    def test_replay(self):
        self.assertEqual(json.loads(json.dumps(m.demo())),json.loads(Path('examples/compare.json').read_text()))
