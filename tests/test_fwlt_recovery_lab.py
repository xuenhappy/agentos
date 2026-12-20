"""Deterministic checks for the CPU-only loop and the two output channels."""
import itertools
import math
import unittest

import fwlt_recovery_lab as lab


class LoopTests(unittest.TestCase):
    def test_synchronous(self):
        initial=lab.State()
        s,*_=lab.advance(initial,0,lab.stimulus(0))
        self.assertEqual(s.cells,(.225,0.,0.,0.))
        self.assertEqual(initial,lab.State())
        s2,*_,gap=lab.advance(s,1,lab.stimulus(1))
        self.assertAlmostEqual(gap,.1125)
        self.assertAlmostEqual(s2.cells[2],.050625)
        self.assertAlmostEqual(s2.cells[3],.016875)
        self.assertEqual(sum(map(len,lab.MASKS)),13)

    def test_box_invariance_on_vertices(self):
        for u in itertools.product((-1,1),(-1,1),(0,1),(0,1)):
            for x in itertools.product((-1,1),(0,1),(-1,1),(0,1)):
                for g in (0.,.45,.95,1.):
                    y=lab.transform(u,x,g)
                    self.assertTrue(lab.valid_cells(y))
                    if not g:
                        self.assertEqual(y,x)

    def test_reject_invalid(self):
        for sample in (lab.Sample(1,1,1),lab.Sample(-1,1,1),lab.Sample(0,1,True),
                       lab.Sample(0,2,1),lab.Sample(0,1,1,1)):
            with self.assertRaises(ValueError):
                lab.observe(0,sample)
        for bad in (math.nan,math.inf,-1.01,1.01):
            with self.assertRaises(ValueError):
                lab.transform((0,0,0,0),(0,0,bad,0),.45)
            with self.assertRaises(ValueError):
                lab.transform((0,0,0,0),(0,0,0,0),bad)
        with self.assertRaises(ValueError):
            lab.advance(lab.State(),2,lab.stimulus(2))
        with self.assertRaises(ValueError):
            lab.gate(1,lab.State(0),(1,1,0,0),False,lab.Mailbox())
        for kw in ({"mode":"unknown"},{"fault_width":9},{"n":31}):
            with self.assertRaises(ValueError):
                lab.run(**kw)

    def test_isolated_emergency(self):
        s,f,I,hold,g,_=lab.advance(lab.State(),0,lab.Sample(0,1,1,True))
        self.assertTrue(f and hold)
        self.assertEqual(I,(1,1,0,1))
        self.assertEqual(s.affect,0)
        self.assertEqual(g,.95)
        self.assertAlmostEqual(s.cells[1],.95/4)

    def test_schedule(self):
        rows,events=lab.run()
        self.assertEqual([r.tick for r in rows if r.held],[8,9,10,11,12,20,21,22])
        self.assertEqual([r.tick for r in rows if r.gain>.5],list(range(8,15))+list(range(20,25)))
        self.assertEqual([r.tick for r in rows if not r.fresh],[20,21])
        self.assertEqual([r.tick for r in rows if r.conflict],[8,9,10,20,21])
        self.assertAlmostEqual(rows[10].affect,.875)
        self.assertAlmostEqual(rows[20].affect,.5+.875/1024)
        self.assertEqual([e.tick for e in events],[6,8,16,20,29])
        self.assertAlmostEqual(events[1].payload[1],.39801911499625425)
        self.assertAlmostEqual(events[3].payload[1],.4676302582350623)

    def test_comparisons(self):
        expected={
            "full":([6,16,29],[16,29],27),
            "fixed":([6,None,None],[None,None],29),
            "fast":([2,16,27],[16,27],27),
            "no_ahc":([6,None,None],[None,None],29),
            "cold":([None,None,None],[None,None],30),
            "trust_age":([6,16,20],[16,None],28)}
        for mode in lab.MODES:
            x=lab.evaluate(*lab.run(mode))
            self.assertEqual(([None if x[k]=="miss" else x[k][0] for k in "ABC"],
                              x["first_stable"],x["silent"]), expected[mode])
            self.assertEqual(x["images"],[8] if mode=="trust_age" else [8,20])
            for k in "ABC":
                if x[k]!="miss":
                    right=mode!="trust_age" or k!="C"
                    self.assertEqual(x[k][2],"correct" if right else "wrong")

    def test_boundaries_and_direction(self):
        box=lab.Mailbox()
        req=(lab.Request("T",1,3),)
        for k in (0,3):
            self.assertFalse(lab.gate(k,lab.State(k,(0.,0.,.45,0.)),
                                      (1,1,0,0),False,box,req,())[2])
        for I in ((-1,-1,0,0),(1,1,1,0),(1,1,0,1),(0,0,0,0)):
            self.assertFalse(lab.gate(1,lab.State(1,(0.,0.,.45,0.)),I,False,box,req,())[2])
        self.assertTrue(lab.gate(1,lab.State(1,(0.,0.,.45,0.)),
                                 (1,1,0,0),False,box,req,())[2])

    def test_idempotence(self):
        box=lab.Mailbox()
        e=lab.Event("text/T",1,("open",))
        self.assertEqual(box.put(e),"accepted")
        self.assertEqual(box.put(lab.Event(e.key,2,e.payload)),"duplicate")
        with self.assertRaises(ValueError):
            box.put(lab.Event(e.key,2,("closed",)))
        self.assertEqual(box.entries,{e.key:e})

    def test_restart(self):
        for mode,width in itertools.product(lab.MODES,range(9)):
            self.assertEqual(lab.run(mode,False,fault_width=width),
                             lab.run(mode,True,fault_width=width))

    def test_common_failure(self):
        for mode,verdicts in (("full","CMMMMMMWW"),("fast","CCCWWWWWW")):
            for width,v in enumerate(verdicts):
                x=lab.evaluate(*lab.run(mode,fault_width=width))["A"]
                self.assertEqual(v,"M" if x=="miss" else x[-1][0].upper())

    def test_evaluation_not_feedback(self):
        rows,events=lab.run(n=2048)
        self.assertEqual((rows[:32],events),lab.run())
        self.assertTrue(all(lab.valid_cells(r.cells) for r in rows))
        self.assertFalse(any(r.receipts for r in rows[31:]))
        self.assertGreater(rows[-1].cells[2],rows[31].cells[2])


if __name__=="__main__":
    unittest.main()
