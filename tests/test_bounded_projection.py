from pathlib import Path
from itertools import product
import json
import unittest
import bounded_projection as m

class ProjectTests(unittest.TestCase):
    def test_state_oracle(self):
        for length in range(6):
            for events in product(m.EVENTS, repeat=length):
                x=m.replay(events)
                def last(a,b):
                    return next((e for e in reversed(events) if e in (a,b)),None)==a
                self.assertEqual(x.pending,last("change","calibrate"))
                self.assertEqual(x.alarm,last("alarm","clear"))

    def test_suffix(self):
        for n in (0,1,3,1000):
            c=m.counterexample(n)
            self.assertEqual(c["left"][1:],c["right"][1:])
            self.assertNotEqual(*c["labels"])

    def test_bits(self):
        self.assertEqual(m.min_fields([],0)["fields"],[])
        self.assertEqual(m.min_fields([0],1)["fields"],["pending"])
        self.assertEqual(m.min_fields([1],1)["fields"],["alarm"])
        self.assertIsNone(m.min_fields([0,1],1)["fields"])
        self.assertEqual(m.min_fields([0,1],2)["fields"],["pending","alarm"])
        for fields,x,y in m.min_fields([0,1],1)["conflicts"]:
            a,b=m.replay(x),m.replay(y)
            self.assertTrue(all(getattr(a,f)==getattr(b,f) for f in fields))
            self.assertNotEqual(a.answers(),b.answers())

    def test_deadline(self):
        self.assertEqual(m.demo()["repair"],["unknown","inspect","unknown"])
        self.assertEqual(m.select_query(m.Snapshot(),"alarm",5,4,"alarm"),"expired")
        self.assertEqual(m.select_query(m.Snapshot(),"alarm",5,5,"alarm"),"free")

    def test_invalid(self):
        with self.assertRaises(ValueError):m.replay(["missing"])
        with self.assertRaises(ValueError):m.counterexample(-1)
        with self.assertRaises(ValueError):m.min_fields([2],2)
        with self.assertRaises(ValueError):m.select_query(m.Snapshot(),"alarm",2,4,"pending",1)

    def test_saved(self):
        path=Path(__file__).resolve().parents[1]/"examples"/"bounded_projection.json"
        self.assertEqual(json.loads(path.read_text()),m.demo())
