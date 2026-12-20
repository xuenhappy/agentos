import unittest
from kernel import experiment
from experience_trace import run


class ExperienceTraceTests(unittest.TestCase):
    def test_match(self):
        trace=list(run())
        expected=experiment()['control']
        self.assertEqual(len(trace),len(expected))
        for r,(k,s,a,u) in zip(trace,expected):
            self.assertEqual(r.k,k)
            self.assertAlmostEqual(r.spc,s)
            self.assertAlmostEqual(r.ahc,a)
            self.assertAlmostEqual(r.actual,u)

    def test_cuts(self):
        full=list(run())
        self.assertEqual([r.k for r in full if r.probe],[3])
        for cut in ("slow","direct","self","actuator"):
            rows=list(run(cut))
            self.assertEqual([r.spc for r in rows],[r.spc for r in full])
            self.assertEqual([r.ahc for r in rows],[r.ahc for r in full])
            if cut=="self":
                self.assertFalse(any(r.probe for r in rows))
            elif cut=="actuator":
                self.assertTrue(any(r.command for r in rows))
                self.assertFalse(any(r.actual for r in rows))

    def test_instant(self):
        rows=list(run("instant"))
        self.assertEqual(rows[8].request,1.)
        self.assertEqual(rows[9].request,0.)
        self.assertAlmostEqual(sum(r.actual for r in rows[9:])*.5,.75)

    def test_rollout(self):
        self.assertNotEqual(list(run(feedback=True))[4].load,
                            list(run("self",True))[4].load)
        self.assertRaises(ValueError,list,run("other"))
        self.assertRaises(ValueError,list,run(samples=[float('nan')]))
