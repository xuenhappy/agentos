import unittest
from math import inf
from spc_tce_loop import kl, project_first, simulate


class LoopChecks(unittest.TestCase):
    def test_projection(self):
        p=(.2,.3,.5)
        for q0 in (.1,.4,.8):
            q=project_first(p,q0)
            for f in (.2,.5,1.):
                r=q0,(1-q0)*f,(1-q0)*(1-f)
                self.assertAlmostEqual(kl(r,p),kl(r,q)+kl(q,p))
            self.assertAlmostEqual(kl(q,project_first(q,q0)),0)
        self.assertEqual(kl((1,0),(0,1)),inf)
        self.assertRaises(ValueError,project_first,(1,0),.4)
        self.assertRaises(ValueError,kl,(.4,.4),(.5,.5))

    def test_timing(self):
        data=list(simulate([.6,0,0]))
        self.assertEqual(data[0].executed,0)
        self.assertAlmostEqual(data[1].request,-.336)
        self.assertEqual(data[1].executed,-.25)
        self.assertAlmostEqual(data[1].after,.29)
        lag=list(simulate([.6,0,0],delay=1))
        self.assertEqual(lag[1].executed,0)
        self.assertEqual(lag[2].executed,-.25)

    def test_invalid(self):
        for opts in (dict(fast=.1),dict(delay=-1),dict(limit=-1)):
            with self.assertRaises(ValueError):
                list(simulate([1],**opts))
