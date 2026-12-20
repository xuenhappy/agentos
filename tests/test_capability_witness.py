import unittest
from capability_witness import probes, witness, feedback, library


class WitnessTest(unittest.TestCase):
    def test_nonlocal(self):
        self.assertIsNone(witness([("same",1),("same",1)]))
        self.assertEqual(witness([("same",1),("other",0),("same",0)]),(0,2))

    def test_probes(self):
        a=library()
        self.assertEqual(probes(a),(1,2))
        self.assertIsNone(probes((a[0],a[0])))
        self.assertEqual(probes((a[0],)),())
        with self.assertRaises(ValueError):
            probes(((1,),(1,2)))

    def test_feedback(self):
        self.assertAlmostEqual(feedback(.6,100)[-1],.1)
        self.assertEqual(feedback(1.2,20)[-1],1.)
        with self.assertRaises(ValueError):
            feedback(float("nan"))
