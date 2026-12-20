import unittest
from memory_triangle import (Context, Rule, record, recall, consolidate, interpret,
                             correct, activate, classes, run)


class MemoryTriangle(unittest.TestCase):
    def test_queries(self):
        result = run()
        self.assertEqual((result["100"]["first"],result["010"]["first"]), (1,2))
        for label in ("100","010"):
            r = result[label]
            self.assertEqual(r["p"],1/3)
            self.assertEqual(r["recalled"],"e3")
            self.assertEqual(r["corrected_p"],.5)
            self.assertIsNone(r["at5"])
            self.assertEqual(r["at6"],1/3)

    def test_classes(self):
        for n in range(2,11):
            self.assertEqual(classes(n),(2*n,2*(n-2)))

    def test_provenance_and_versions(self):
        h = {}
        obs = Context("g",1,1)
        e = record(h,"x",0,obs)
        self.assertEqual(record(h,"x",0,obs),e)
        with self.assertRaises(ValueError):
            record(h,"x",0,Context("g",1,0))
        with self.assertRaises(PermissionError):
            record(h,"y",0,Context("g",1,1,"prediction"))
        self.assertEqual(recall(h,"g",1),())
        self.assertEqual(recall(h,"g",2,0),())
        r = consolidate(h,"g",2)
        self.assertEqual(interpret(e,r),("x",1,0))
        self.assertEqual(e.evidence,obs)
        hold = correct(h,"x",obs,r,True)
        self.assertEqual(activate(Rule("g",2,.5,()),"g",2,hold),.5)
        with self.assertRaises(PermissionError):
            correct(h,"q",obs,r,False)
        record(h,"z",0,obs)
        with self.assertRaises(ValueError):
            consolidate(h,"g",3)
