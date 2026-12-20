import unittest
from math import exp
from structure_flux import retain,run,strength

class FluxTests(unittest.TestCase):
    def test_update(self):
        self.assertAlmostEqual(strength(1,.1,0,40),exp(-4))
        self.assertAlmostEqual(strength(1,0,.2,2),1.4)
        self.assertAlmostEqual(strength(1,.1,.2,2),
                               strength(strength(1,.1,.2,1),.1,.2,1))
        self.assertRaises(ValueError,strength,1,-1,0,2)

    def test_selection(self):
        data=[(k,k%10==0) for k in range(100)]
        sample,kept=retain(data,5)
        self.assertEqual((sample,kept),retain(data,5))
        self.assertEqual(len(set(sample)),5)
        self.assertEqual(kept,list(range(0,100,10)))
        self.assertFalse(set(sample)&set(kept))
        self.assertEqual(retain(data,0)[0],[])

    def test_gates(self):
        rows=list(run([0]*40))
        self.assertEqual(next(r.index for r in rows if r.action=="replay"),3)
        self.assertTrue(all(r.action!="replay" for r in run([0]*40,approved=False)))
        self.assertTrue(all(r.action!="replay" for r in run([1]*40)))
        self.assertEqual(next(run([0],gain=10,fatigue=1)).action,"rest")
        self.assertRaises(ValueError,list,run([float('nan')]))
