from unittest import TestCase
from itertools import product
from fractions import Fraction as F
from choice_paths import path, enumerate_paths, surface


class Choices(TestCase):
    def test_exact(self):
        self.assertEqual(path(1)[-1]-path(0)[-1],F(18,125))
        self.assertEqual(path(1)[-1],F(143,250))

    def test_every_cut(self):
        for start in (0,1):
            for pins in product((None,0,1),repeat=4):
                do={i:x for i,x in enumerate(pins) if x is not None}
                self.assertEqual(path(start,do),enumerate_paths(start,do))
                if do:
                    self.assertEqual(path(0,do)[-1],path(1,do)[-1])

    def test_neutral(self):
        prior=[(F(0),F(1))]*4
        self.assertEqual(path(1,tables=prior)[-1],1)
        prior[2]=(F(1,2),F(1,2))
        self.assertEqual(path(1,tables=prior)[-1],path(0,tables=prior)[-1])

    def test_mix(self):
        rates=(F(19,20),F(3,5))
        self.assertEqual(surface(rates,F(1,2)),F(31,40))
        self.assertEqual(surface(rates,F(1,10)),F(183,200))
