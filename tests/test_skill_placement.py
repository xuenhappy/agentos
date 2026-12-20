import unittest
from skill_placement import compile_table,SCENES,benefit,encode,decode,Scene


class Placement(unittest.TestCase):
    def test_table(self):
        self.assertEqual(compile_table(SCENES,lambda s:s.color)[1],("gray","white"))
        t,w = compile_table(SCENES,lambda s:s.grip)
        self.assertFalse(w)
        for row in SCENES:
            self.assertIn(t[row.grip], row.accepted)
        new = Scene("red", "dry", frozenset(("wait",)))
        self.assertNotIn(t[new.grip], new.accepted)

    def test_codec(self):
        prefix = b"MEASURE-0012"
        for n in (1,2,4,256):
            fields = [(i,1000+i,i%2) for i in range(n)]
            a,b = [encode(prefix, fields, x) for x in (False, True)]
            self.assertEqual(len(a)-len(b),12*(n-1))
            self.assertEqual(decode(a),decode(b))
            with self.assertRaises(ValueError):
                decode(a[:-1])

    def test_savings(self):
        self.assertLess(benefit(5), 0)
        self.assertGreater(benefit(10), 0)
        self.assertAlmostEqual(benefit(10)+60, 60/.69314718056)
