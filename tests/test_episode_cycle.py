import importlib.util
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from episode_cycle import Archive, trial, METHODS, rank


def add(log,i,t):
    log.write(("A","van",i),t,[(0,0),(i,1)],[(1,0)],"gate")


class Publication(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = str(Path(tmp.name)/"cycle.db")
        with closing(Archive(self.path)) as log:
            add(log,1,10)
            add(log,2,30)
            self.assertEqual(log.publish(log.capture()),1)
            add(log,3,15)  # delayed observation

    def test_crash(self):
        # Child runs against this test's temporary file. No shell commands or signals.
        script = """
import os,sys
from episode_cycle import Archive
log=Archive(sys.argv[1])
def fault(phase):
    if phase==sys.argv[2]:
        os._exit(71)
log.publish(log.capture(),fault)
"""
        for phase,expected in (("staged",1),("switched",1),("committed",2)):
            p = subprocess.run([sys.executable,"-c",script,self.path,phase],
                               cwd=Path(__file__).resolve().parents[1],timeout=20)
            self.assertEqual(p.returncode,71)
            with closing(Archive(self.path)) as log:
                v=log.current()
                self.assertEqual((v.base,v.cut,len(v.rows)),(expected,expected+1,expected+1))
                self.assertEqual(len(log.read_generation(1).rows),2)
                self.assertEqual(log.db.execute("PRAGMA integrity_check").fetchone(),("ok",))

    def test_prefix_and_stale(self):
        with closing(Archive(self.path)) as log:
            old = log.current()
            proposed = log.capture()
            add(log,4,40)
            log.publish(proposed)
            self.assertEqual(log.current().cut,3)
            self.assertEqual(log.read_generation(old.base),old)
            self.assertEqual(rank(log.current().rows,(3,1),1),(3,))
            with self.assertRaises(ValueError):
                log.publish(proposed)
            log.publish(log.capture())
            self.assertEqual(log.current().cut,4)

    def test_reject(self):
        with closing(Archive(self.path)) as log:
            v=log.capture()
            for bad in (v.rows[:-1],v.rows[:2]+((3,15,(0.,1.)),),
                        v.rows[:2]+((3,50,v.rows[-1][2]),)):
                with self.assertRaises(ValueError):
                    log.publish(replace(v,rows=bad))
                self.assertEqual(log.current().cut,2)

    def test_old_reader(self):
        with closing(Archive(self.path)) as reader, closing(Archive(self.path)) as writer:
            seen=[]
            writer.publish(writer.capture(),lambda _: seen.append(reader.current().cut))
            self.assertEqual(seen,[2,2,3])


class Experiments(unittest.TestCase):
    def test_same_steps(self):
        runs = [trial(m) for m in METHODS]
        self.assertEqual([r.steps for r in runs],[92]*3)
        self.assertEqual([r.size for r in runs],[0,8,3])
        self.assertEqual([r.rare for r in runs],[0,0,1])
        self.assertEqual([r.retrieval for r in runs],[0,1/3,1])
        self.assertEqual([r.compression for r in runs],[0,1,8])
        self.assertAlmostEqual(runs[0].forgotten,4.3264,places=4)
        self.assertEqual(runs[0].adapt,4)

    def test_paired(self):
        for m in METHODS:
            self.assertEqual(trial(m,4),trial(m,4))
        base = trial("direct")
        liquid = [trial("liquid",i) for i in range(32)]
        self.assertTrue(all(r.forgotten<base.forgotten for r in liquid))
        self.assertTrue(all(r.adapt>base.adapt for r in liquid))
        self.assertTrue(any(r.adapt==13 for r in liquid))

    def test_capacity(self):
        with self.assertRaises(ValueError):
            trial("liquid",cap=2)
        self.assertEqual(trial("fifo",cap=24).rare,1)
        self.assertEqual(trial("fifo",cap=24).compression,1.)


@unittest.skipUnless(importlib.util.find_spec("torch"),"optional PyTorch is not installed")
class OptionalLoop(unittest.TestCase):
    def test_private_step(self):
        import copy
        import torch
        from episode_neural import StructuralMemory, ParticleStore, train_step
        torch.manual_seed(9)
        store = ParticleStore(4,2,2)
        for j in (1,2,3):
            store.write(j,torch.tensor([1.,0.]),torch.zeros(2),torch.tensor([2.,0.]))
        deployed = StructuralMemory(2,1,8)
        snapshot = copy.deepcopy(deployed.state_dict())
        candidate = copy.deepcopy(deployed)
        slots = store.sample(3)
        train_step(candidate,torch.optim.SGD(candidate.parameters(),lr=.01),
                   store.start[slots],torch.ones(3,1),store.end[slots])
        for key,old in snapshot.items():
            torch.testing.assert_close(old,deployed.state_dict()[key])
        self.assertTrue(any(not torch.equal(old,candidate.state_dict()[k])
                        for k,old in snapshot.items()))
