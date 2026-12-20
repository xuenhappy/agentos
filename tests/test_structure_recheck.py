import unittest
from structure_recheck import review_scope, stability, payback
from kernel import consolidate, Observation

class TestReview(unittest.TestCase):
    def test_change(self):
        deps=dict(material=[],sensor=[],wet=["material","sensor"],step=["wet"],speed=[],turn=["speed"])
        self.assertEqual(review_scope(deps,["material"],1),(["step","wet"],["wet"],["step"]))
        self.assertEqual(review_scope(deps,["material"],0),(["step","wet"],[],["step","wet"]))
    def test_cycle_and_unknown(self):
        self.assertEqual(review_scope(dict(a=[],b=["a","c"],c=["b"]),["a"],1),(["b","c"],[],["b","c"]))
        with self.assertRaises(ValueError):
            review_scope(dict(a=[],b=["a","c"]),["a"],2)
    def test_flow(self):
        self.assertAlmostEqual(stability(.2,3,1,100),.75)
        self.assertEqual(stability(.3,0,0,7),.3)
        self.assertAlmostEqual(stability(stability(.2,.3,.1,2),.3,.1,3),stability(.2,.3,.1,5))
    def test_payback(self):
        self.assertIsNone(payback(2,3,9))
        self.assertIsNone(payback(3,3,9))
        self.assertAlmostEqual(payback(4,3,9),18)
    def test_stages(self):
        def records(batch,reverse):
            return [Observation(f"{batch}_{s}_{i}",s,int(s=="wet")^reverse) for s in ["wet","dry"] for i in range(4)]
        a=records("train",0)
        b=records("test",0)
        results=consolidate(a+a,b)
        self.assertAlmostEqual(results["wet"][0],5/6)
        self.assertAlmostEqual(results["dry"][0],1/6)
        for _,v in results.values():
            self.assertAlmostEqual(v,2/9)
        self.assertFalse(consolidate(a,records("test",1)))
        with self.assertRaises(ValueError):
            consolidate(a,a)
        with self.assertRaises(ValueError):
            consolidate(a+records("train",1),b)
