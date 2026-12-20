from fractions import Fraction as F
from itertools import product
from unittest import TestCase
from exposure_plan import peak,invariant,run


class Exposure(TestCase):
    def test_peaks(self):
        self.assertEqual(run(4,1),[6,F('8.24'),F('9.6736'),F('10.591104')])
        self.assertFalse(invariant(10,1))
        self.assertTrue(invariant(10,2))
        self.assertEqual(peak(10,2),F('8.24'))

    def test_monotone(self):
        for r,a,d,b in product(range(4),range(5),range(5),range(4)):
            xs=[peak(i,r,F(a,5),d,b) for i in range(11)]
            self.assertEqual(sorted(xs),xs)
            self.assertEqual(invariant(10,r,alpha=F(a,5),load=d,service=b),all(x<=10 for x in xs))

    def test_invalid(self):
        for data in [(-1,0),(0,-1),(1,1,1),(1,True),(1,1,0,-1)]:
            with self.assertRaises(ValueError):
                peak(*data)
