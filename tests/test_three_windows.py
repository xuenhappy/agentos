from unittest import TestCase
from fractions import Fraction as F
from three_windows import delayed, sample, responses


class Windows(TestCase):
    def test_timeline(self):
        self.assertEqual(delayed()[8:],list(map(F,['-2.552','-1.34432','1.71808'])))
        self.assertEqual(delayed(lag=False)[10],F(1,5**10))
    def test_schedule(self):
        self.assertEqual(responses(1),[[F(3,4),0,F(1,8)],[F(1,16),F(15,16),0],[0,F(1,64),F(63,64)]])
        self.assertEqual(responses(2)[2][0],F(1,1024))
    def test_exact(self):
        self.assertEqual(responses(10),responses(10,d=2))
        self.assertEqual(sample((1,1,1),64,(1,1,1)),(1,1,1))
        self.assertTrue(max(sample((1,1,1),64))<1)
        self.assertTrue(min(sample((1,1,1),64,(2,1,1)))>1)
    def test_contract(self):
        for args in ({'dt':2},{'d':0},{'abc':(-1,1,1)}):
            with self.assertRaises(ValueError):responses(1,**args)
