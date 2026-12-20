from unittest import TestCase
from itertools import product
from stage_gate import Gate,replay


class StageTests(TestCase):
    def test_path(self):
        r=replay()
        self.assertEqual([t for t,_,_,_,_,on in r if on],[5,6,7,8,12,13])
        self.assertEqual(r[13][2],'blocked')
        self.assertEqual(r[14][2],'unknown')

    def test_threshold(self):
        for seq in product((59,60,61,79,80,81),repeat=5):
            g=Gate()
            actual=[g.step(x)[-1] for x in seq]
            a,b,c=[sum(seq[j:j+3]) for j in range(3)]
            self.assertEqual(actual,[False,False,False,a>240 and b>240,
                             (a>240 and b>240 and c>=180) or (b>240 and c>240)])

    def test_absent(self):
        for value,veto in [(None,False),(99,True)]:
            g=Gate()
            self.assertTrue([g.step(99)[-1] for i in range(5)][-1])
            self.assertFalse(g.step(value,veto)[-1])
            self.assertEqual([g.step(99)[-1] for i in range(4)],[False]*3+[True])

    def test_range(self):
        for x in [101,-1,True,1.1,float('nan')]:
            with self.assertRaises(ValueError):
                Gate().step(x)
