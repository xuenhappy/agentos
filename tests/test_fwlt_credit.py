import unittest
from fwlt_credit import Ledger, event_loss


class LedgerTests(unittest.TestCase):
    def test_accounting(self):
        b = Ledger()
        self.assertTrue(b.post('a', 2, 5, {'p':50, 'q':50}))
        self.assertFalse(b.post('a', 2, 5, {'q':50, 'p':50}))
        self.assertEqual(sum(b.cost.values()), 5)
        with self.assertRaises(ValueError):
            b.post('a', 2, 6, {'p':100})
        with self.assertRaises(ValueError):
            b.post('b', 2, 1, {'q':95})
        self.assertEqual(sum(b.cost.values()), 5)

    def test_feedback(self):
        b = Ledger()
        with self.assertRaises(KeyError):
            b.verify('r', 'a', 5, 10, {})
        b.post('a', 2, 5, {'g':100})
        with self.assertRaises(ValueError):
            b.verify('r', 'a', 1, 10, {})
        self.assertTrue(b.verify('r', 'a', 5, -10, {'x':30}))
        self.assertFalse(b.verify('r', 'a', 12, -10, {'x':30}))
        self.assertEqual(b.credit['unknown'], -7)
        with self.assertRaises(ValueError):
            b.verify('r', 'a', 6, -10, {'x':100})
        self.assertEqual(sum(b.credit.values()), -10)

    def test_sequence(self):
        exp = [(1,3,'stop'), (6,8,'report')]
        self.assertEqual(event_loss(exp, [(2,'stop'), (3,'stop'), (9,'report')]), 7)
        self.assertEqual(event_loss(exp, [(1,'stop'), (8,'report')]), 0)
        self.assertEqual(event_loss(exp, []), 6)
        self.assertEqual(event_loss([], [(1,'stop')]), 2)
        self.assertEqual(event_loss([(0,2,'x'),(1,3,'x')], [(2,'x')]), 3)
        with self.assertRaises(ValueError):
            event_loss(exp, [(2,'stop'),(1,'stop')])
