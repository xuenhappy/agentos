from unittest import TestCase
from itertools import product,permutations
from transfer_probe import benchmark,decay,group_by_source


class TransferProbe(TestCase):
    def test_matrix(self):
        r=benchmark()
        for x in 'repeat rename scramble'.split():
            self.assertEqual(r[x+'_relation']['correct'],12)
        self.assertEqual(r['scramble_surface']['false_join'],4)
        self.assertEqual(r['scramble_surface']['missed'],4)
        self.assertEqual(r['rename_cache']['covered'],0)

    def test_order(self):
        for assignment in product(range(3),repeat=4):
            expected=group_by_source(range(4),assignment)
            for order in permutations(range(4)):
                self.assertEqual(group_by_source(order,assignment),expected)
                for i,j in permutations(range(4),2):
                    self.assertEqual(any({i,j}<=s for s in expected),assignment[i]==assignment[j])

    def test_interval(self):
        for v,b,r,t in product((0,1,3,.01),repeat=4):
            self.assertAlmostEqual(decay(v,b,r,2*t),decay(decay(v,b,r,t),b,r,t))

    def test_limit(self):
        self.assertAlmostEqual(decay(1,.1,1e-10,10),2)
        with self.assertRaises(ValueError):
            decay(1,2,3,-1)
