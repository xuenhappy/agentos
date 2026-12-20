import unittest
from capability_route import experiment, plan, Edge


class RouteTests(unittest.TestCase):
    def test_probes(self):
        self.assertEqual(experiment("cached"),experiment("search"))
        self.assertEqual(experiment("cached",True)[1],"withheld")
        self.assertEqual(experiment("conditional",True),experiment("search",True))
        self.assertNotEqual(experiment("conditional",False,2),experiment("search",False,2))

    def test_stateful(self):
        self.assertEqual(plan("A","G",{("A","G")}), (("A","B","G"),5))
        self.assertIsNone(plan("S","G",{("A","G"),("B","G")}))
        self.assertEqual(plan("G","G"),(("G",),0))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            plan("S","G",weight=-1)
        with self.assertRaises(ValueError):
            plan("S","G",edges=(Edge("S","G",-1,0),))
