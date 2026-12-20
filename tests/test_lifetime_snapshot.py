import unittest
from dataclasses import replace
from lifetime_snapshot import State,accept,issue,fit,revoke,commit,demo

class TestLifetimeSnapshot(unittest.TestCase):
    def setUp(self):
        s=issue(issue(State(),"a","A",10),"b","B",10)
        self.s=accept(accept(s,"b",7),"a",7)
        self.p=fit(self.s)
        self.h=(("C",10,7),)
    def test_demo(self):
        x=demo()
        self.assertEqual(x["predicted_after"],7)
        self.assertEqual(x["after"]["receipts"][-1]["action"]["version"],0)
        self.assertEqual(x["after"]["version"],1)
    def test_pending(self):
        with self.assertRaises(ValueError): accept(self.s,"z",4)
        self.assertEqual(accept(self.s,"b",7),self.s)
        with self.assertRaises(ValueError): accept(self.s,"b",8)
        with self.assertRaises(ValueError): issue(self.s,"a","D",11)
    def test_revoke(self):
        with self.assertRaises(ValueError): commit(revoke(self.s),self.p,self.h)
        s=revoke(issue(self.s,"z","E",3))
        self.assertFalse(accept(s,"z",4).allowed)
    def test_old_snapshot(self):
        s=issue(self.s,"c","D",10)
        with self.assertRaises(ValueError): commit(s,self.p,self.h)
        with self.assertRaises(ValueError): commit(accept(s,"c",7),self.p,self.h)
        with self.assertRaises(ValueError): commit(commit(self.s,self.p,self.h),self.p,self.h)
    def test_heldout(self):
        for h in ((),(("A",10,7),),(("C",10,10),),(("X",10,7),("X",10,7))):
            with self.assertRaises(ValueError): commit(self.s,self.p,h)
    def test_validation(self):
        with self.assertRaises(ValueError): fit(State())
        with self.assertRaises(ValueError): commit(self.s,replace(self.p,correction=-2),self.h)
        with self.assertRaises(ValueError): accept(self.s,"a",7.0)

