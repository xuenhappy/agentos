import unittest,random,itertools,math
from kernel import *
class Tests(unittest.TestCase):
    def test_oracle(self):
        rng=random.Random(48)
        for _ in range(500):
            vec=lambda lim:tuple(rng.randrange(lim) for _ in range(3))
            cap=vec(10)
            jobs=[Job(str(i),vec(5),rng.randrange(-3,11),rng.random()<.2) for i in range(rng.randrange(9))]
            feasible=[]
            for mask in range(1<<len(jobs)):
                chosen=[j for i,j in enumerate(jobs) if mask>>i & 1]
                if any(j.required and j not in chosen for j in jobs): continue
                if all(sum(j.cost[d] for j in chosen)<=cap[d] for d in range(3)):
                    feasible.append(sum(j.value for j in chosen))
            res=schedule(jobs,cap)
            self.assertEqual(max(feasible,default=None),None if res is None else res[0])
            if res:
                picked=[j for j in jobs if j.name in res[2]]
                self.assertEqual(sum(j.value for j in picked),res[0])
                self.assertTrue(all(not j.required or j in picked for j in jobs))
                self.assertEqual(tuple(sum(j.cost[d] for j in picked) for d in range(3)),res[1])
    def test_infeasible(self):
        self.assertIsNone(schedule([Job("x",(2,1,1),1,True)],(1,1,1)))
    def test_budget(self):
        with self.assertRaises(ValueError): schedule([],(-1,2,2))
    def test_decay(self):
        self.assertAlmostEqual(decay(decay(1,0,.3,1),0,.7,1),math.exp(-1))
    def test_half(self):
        self.assertEqual(first_half([8,7,4,6]),2)
        self.assertIsNone(first_half([2,1.1]))
        with self.assertRaises(ValueError):first_half([0])
    def test_recovery(self):
        self.assertEqual(recovery([.8,.9,.7,.8,.8,.9],.8,3),(3,5))
        self.assertIsNone(recovery([.9,.6],.8,2))
    def test_duplicate(self):
        x=Observation('id','w',1)
        self.assertFalse(consolidate([x]*8,[Observation('j','w',1)]))
        with self.assertRaises(ValueError):consolidate([x],[x])
    def test_reversal(self):
        e=experiment()
        self.assertEqual(set(e['accepted']),{'wet','dry'})
        self.assertFalse(e['conflict'])
    def test_swap(self):
        w=Workspace([[(1,1.)],[(0,1.)]])
        w.tick([1,0]);self.assertEqual(w.z,(.25,0.))
        with self.assertRaises(ValueError):w.tick([float('nan'),0])
    def test_events(self):
        events=experiment()['workspace']
        self.assertEqual(sum('probe' in r[-1] for r in events),2)
        self.assertEqual(sum('report' in r[-1] for r in events),4)
    def test_credit(self):
        row=('a','obs',0)
        c,r=credit([row,row,('b','exec',2)],100000,9,2)
        self.assertAlmostEqual(c['obs'],3)
        self.assertAlmostEqual(sum(c.values())+r,9)
        self.assertEqual(credit([],3,9,2),({},9))
    def test_stale(self):
        self.assertEqual(control([],[.1],.5,.1,.1),(None,.5,.1))
    def test_bounded(self):
        a=c=0.
        for i in range(200):
            prev=c;s,a,c=control([i%2],[.1,.2,.3],a,.2,c)
            self.assertTrue(0<=c<=1 and abs(c-prev)<.100001)
    def test_delay(self):
        self.assertLess(abs(residual(1.1,0)[-1]),.001)
        self.assertGreater(max(map(abs,residual(1.1,1))),2)
