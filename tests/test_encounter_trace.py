from dataclasses import replace
import unittest
from encounter_trace import Point,Contact,run,estimate,segment,verdict


class Encounters(unittest.TestCase):
    def test_loss(self):
        cases = run()
        c = Contact(**cases["full"]["record"])
        self.assertEqual((c.start,c.end,c.count,c.peak,c.peak_tick,c.mean),(0,100,100,14,47,4.1))
        self.assertEqual(cases["missing_peak"]["verdict"],"unknown")
        self.assertEqual(cases["missing_other"]["verdict"],"exceeds")
        self.assertEqual(verdict(c,14),"within")

    def test_simulation(self):
        c = Contact(**run()["full"]["record"])
        other = replace(c,key="R:0",foot="R",mean=4,peak=4,peak_tick=0)
        fake = replace(c, source="predicted")
        out = estimate([c]*100+[other]+[fake]*100)
        self.assertEqual(out,dict(observed=2,decidable=2,exceed_fraction=.5))
        with self.assertRaises(ValueError):
            estimate([c, replace(c,peak=15)])

    def test_state(self):
        done,start=segment([Point(i,x) for i,x in enumerate([0,2,1.5,None,2,1,2])],"L")
        self.assertEqual((len(done),start,done[0].peak_tick),(1,6,1))
        with self.assertRaises(ValueError):
            segment([Point(1,4),Point(3,0)],"L")
        with self.assertRaises(ValueError):
            segment([Point(1,float("nan"))],"L")
