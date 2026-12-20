from dataclasses import replace
import unittest
import functional_recovery as model


class RecoveryWindowTest(unittest.TestCase):
    def test_timing(self):
        r=model.evaluate(model.example(),3,.5,2.5)
        self.assertEqual((r["start"],r["confirm"],r["evidence"]),(2,3,4))
        self.assertAlmostEqual(r["loss"][0],1.11)
        self.assertTrue(r["by_due"])
        self.assertEqual((r["cost_to_start"],r["internal_steps"]),(7,4))
        self.assertFalse(r["robust"])

    def test_censoring(self):
        r=model.evaluate(model.example()[:6],3)
        self.assertTrue(r["censored"])
        self.assertIsNone(r["start"])
        self.assertIsNone(r["cost_to_start"])

    def test_component_and_governance(self):
        new=model.example()
        new[5]=replace(new[5],eligible=False)
        self.assertTrue(model.evaluate(new,3)["censored"])
        s=model.Sample((1,.79),(.8,.8),(.8,.8),1,1,True,0)
        r=model.evaluate([s],1)
        self.assertFalse(r["robust"])
        self.assertAlmostEqual(r["loss"][1],.01)
        self.assertEqual(r["loss"][0],0.)

    def test_retention(self):
        self.assertEqual(model.preservation({"a":3,"b":1},{"a","b"},{"a"}),.75)
        self.assertIsNone(model.preservation({},set(),set()))
        with self.assertRaises(ValueError):
            model.preservation({"a":1},set(),{"a"})

    def test_invalid(self):
        with self.assertRaises(ValueError):
            model.evaluate([],1)
        with self.assertRaises(ValueError):
            model.evaluate([replace(model.example()[0],quality=(float("nan"),))],1)
