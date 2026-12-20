from dataclasses import replace
import unittest
from packet_trace import kra, step, check, S, O


class PacketTrace(unittest.TestCase):
    def test_reference(self):
        p = kra(S)
        self.assertEqual((p.target_self,p.predicted_external,p.baseline), (16,38,6))
        r = step(S,p,120,17)
        self.assertEqual((r.applied,r.predicted), (4,14))
        self.assertEqual(check(S,r,O), ("open",-1))
        with self.assertRaises(TypeError):
            kra(O)

    def test_sources(self):
        p = kra(S)
        r = step(S,p,120,17)
        for obs in [None,replace(O, action=8),replace(O, session=2),replace(O, sampled=120),
                    replace(O, source="predicted")]:
            self.assertEqual(check(S,r,obs), "pending")
        self.assertIsNone(step(S,p,150,17))
        self.assertIsNone(step(replace(S, revision=8),p,120,17))

    def test_single_writer(self):
        for p in [None, kra(S)]:
            r = step(S,p,120,17,stop=True)
            self.assertEqual((r.applied,r.writer), (0,"protect"))
            self.assertEqual(check(S,r,replace(O,position=11)), ("protected",1))
