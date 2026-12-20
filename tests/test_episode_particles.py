import importlib.util
import math
import sqlite3
import unittest
from episode_particles import Journal, prototype, split, fit, priorities, sample, evolve


class Reference(unittest.TestCase):
    def setUp(self):
        self.j = Journal()
        self.addCleanup(self.j.close)
        self.xs = {}
        for i,v in enumerate(((1,0),(.8,.6),(.6,.8),(0,1)),1):
            self.j.write(("A","b",i),i,[(0,0),v],[(1,0)],"gate")
            self.xs[i] = self.j.index(i)

    def test_facts(self):
        j = self.j
        self.assertEqual(j.write(("A","b",1),1,[(0,0),(1,0)],[(1,0)],"gate"),1)
        with self.assertRaises(ValueError):
            j.write(("A","b",1),1,[(0,0),(1,1)],[(1,0)],"gate")
        with self.assertRaises(ValueError):
            j.write(("A","b",5),5,[(0,0),(1,1)],[],"gate")
        j.explain(1,1,"first")
        j.explain(1,2,"corrected")
        with self.assertRaises(sqlite3.IntegrityError):
            j.explain(1,2,"overwrite")
        self.assertEqual(j.db.execute("SELECT COUNT(*) FROM note").fetchone(), (2,))

    def test_candidates(self):
        j = self.j
        i = j.write(("B","b",1),1,[(0,0),(1,0)],[(1,0)],"gate")
        j.index(i)
        self.assertEqual(j.recall("A",(1,0),3),[(1,1.),(2,.8),(3,.6)])
        self.assertEqual(j.recall("A",(1,0),3,"delta2"),[])
        self.assertEqual([e for e,_ in j.recall("A",(1,1),10)],[2,3,1,4])
        with self.assertRaises(ValueError):
            j.recall("A",(0,0),2)
        with self.assertRaises(ValueError):
            j.regroup([(1,i)],"bad")

    def test_index_failure_preserves_fact(self):
        i = self.j.write(("A","b",5),5,[(0,0)],[],"stop")
        with self.assertRaises(ValueError):
            self.j.index(i)
        self.assertEqual(self.j.db.execute("SELECT count(*) FROM event").fetchone(),(5,))
        self.j.index(i,"constant",lambda s:(1,0))
        self.assertEqual(self.j.recall("A",(1,0),1,"constant"),[(i,1.)])

    def test_macro(self):
        n,m,z,mu,var = prototype((x,1) for x in self.xs.values())
        self.assertEqual((n,m),(4,4))
        self.assertAlmostEqual(z[0],math.sqrt(.5))
        self.assertAlmostEqual(mu[1],.6)
        self.assertAlmostEqual(var,.28)
        for vals in [(((1,0),1),((-1,0),1)),(((1,0),0),)]:
            with self.assertRaises(ValueError):
                prototype(vals)

    def test_rewrite(self):
        j = self.j
        self.assertEqual(split(self.xs,cap=1),())
        self.assertEqual(split(self.xs,threshold=.29),())
        groups = split(self.xs)
        self.assertEqual(groups,((1,2),(3,4)))
        r,(g,) = j.regroup([self.xs],"initial")
        with self.assertRaises(ValueError):
            j.regroup([(1,),(2,)],"lost",g)
        rr,(a,b) = j.regroup(groups,"split",g)
        self.assertEqual(j.at(g,r),(1,2,3,4))
        self.assertEqual(j.at(g,rr),())
        self.assertEqual(j.at(a,rr)+j.at(b,rr),(1,2,3,4))
        with self.assertRaises(ValueError):
            j.regroup(groups,"stale",g)

    def test_update(self):
        self.assertAlmostEqual(evolve(1,2,.4,1,1,.2),math.exp(-.2)+.2)
        self.assertLess(evolve(1,2,.4,1,1,error=0,alpha=.4),
                        evolve(1,2,.4,1,1,error=1,alpha=.4))
        with self.assertRaises(ValueError):
            evolve(1,-2,.4,1,1)
        self.assertAlmostEqual(fit([((0,0),(.5,0),(1,0))]),2.)
        with self.assertRaises(ValueError):
            fit([((0,0),(0,0),(1,0))])

    def test_draw(self):
        self.assertEqual(sample([(1,0,1)],10),[])
        rows = [(2,.5,.9),(1,1,.4),(1,.5,.1),(1,0,2)]
        self.assertEqual(priorities(rows),(.625,.3125,.0625,0))
        self.assertNotIn(3,sample(rows,100))
        with self.assertRaises(ValueError):
            priorities([(1,1,float("nan"))])


@unittest.skipUnless(importlib.util.find_spec("torch"), "optional PyTorch is not installed")
class Neural(unittest.TestCase):
    def test_encoder_and_snapshot(self):
        import torch
        from episode_neural import TrajectoryEncoder, ParticleStore
        torch.manual_seed(7)
        enc, store = TrajectoryEncoder(2,3),ParticleStore(2,3,2)
        x = torch.tensor([[[1.,2.],[0.,1.]],[[3.,4.],[9.,9.]]],requires_grad=True)
        z = enc(x,torch.tensor([2,1]))
        single = enc(x[1:,:1],torch.tensor([1]))
        torch.testing.assert_close(z[1],single[0])
        store.write(9,z[0],x[0,0],x[0,1])
        store.write(8,z[0],x[0,0],x[0,1])
        self.assertFalse(store.z.requires_grad)
        self.assertFalse(list(store.parameters()))
        self.assertEqual(store.recall(z[0],5)[0].tolist(),[8,9])
        store.tick(1,0,[0,0],bonus=.25)
        self.assertAlmostEqual(store.macro([0,1])[0].item(),2.5)
        self.assertEqual(len(store.sample(5)),5)
        with self.assertRaises(BufferError):
            store.write(10,z[0],x[0,0],x[0,1])

    def test_training(self):
        import torch
        from episode_neural import StructuralMemory,train_step
        theta = StructuralMemory(2,1,6)
        q = torch.ones((2,2),requires_grad=True)
        opt = torch.optim.SGD(theta.parameters(),lr=.01)
        loss = train_step(theta,opt,q,torch.ones((2,1)),q)
        self.assertTrue(math.isfinite(loss))
        self.assertIsNone(q.grad)
