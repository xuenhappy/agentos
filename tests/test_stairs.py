import unittest
from stairs import run
class Transfer(unittest.TestCase):
    def test_invariant_surface(self):
        self.assertEqual(run()['A']['means'],dict(never=2,place=1.5,always=1,relation=.5,versioned=.5))
    def test_shift(self):
        self.assertEqual(run()['B']['means']['relation'],2.5)
        self.assertEqual(run()['B']['means']['versioned'],1)
    def test_counts(self):
        for body,report in run().items():
            self.assertEqual(len(report['rows']),20)
            for r in report['rows']:
                if r['policy']=='versioned': self.assertFalse(r['miss'])
