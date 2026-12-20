import math
import unittest
from hybrid_governance import State, Event, SCENARIO, flow, replay, save, restore, run


class HybridGovernance(unittest.TestCase):
    def test_scenario(self):
        r = run()
        self.assertTrue(r["resumed_matches"])
        self.assertEqual([x[3] for x in r["trace"]],
                         ["active","installed","trip","denied","observing","denied",
                          "restricted","denied"])
        self.assertEqual(r["end"]["skill"],2)
        self.assertFalse(r["end"]["active"] or r["end"]["permit"])
        x8 = (1-math.exp(-2))*math.exp(-2)
        self.assertAlmostEqual(r["end"]["x"], .25 + (x8-.25)*math.exp(-1))

    def test_flow(self):
        for k in range(21):
            self.assertAlmostEqual(flow(flow(State(), k), 20).x, flow(State(),20).x)
        with self.assertRaises(ValueError):
            flow(State(t=4),3)
        with self.assertRaises(ValueError):
            flow(State(),4,0)

    def test_invalid_log(self):
        with self.assertRaises(ValueError):
            replay(State(), [Event(1,2,"goal")],1)
        with self.assertRaises(ValueError):
            replay(State(), [Event(1,1,"goal")]*2,1)
        with self.assertRaises(ValueError):
            restore('{"mode":"normal"}')
        with self.assertRaises(ValueError):
            State(mode="protected")
        with self.assertRaises(ValueError):
            replay(State(), [Event(1,1,"what")],3)

    def test_trip_resets_clear_interval(self):
        rows = list(SCENARIO[:5]) + [Event(7,6,"trip"), Event(8,7,"resume")]
        s, trace = replay(State(),rows,10)
        self.assertEqual(s.mode,"protected")
        self.assertIsNone(s.clear_since)
        self.assertEqual(trace[-1][3],"denied")

    def test_each_closed_time(self):
        ref, _ = replay(State(), SCENARIO, 10)
        for tick in range(11):
            s, _ = replay(State(), [e for e in SCENARIO if e.t <= tick], tick)
            res, _ = replay(restore(save(s)), [e for e in SCENARIO if e.t > tick],10)
            self.assertAlmostEqual(ref.x, res.x)
            self.assertEqual((ref.mode, ref.skill,ref.permit,ref.active,ref.last),
                             (res.mode, res.skill,res.permit,res.active,res.last))
