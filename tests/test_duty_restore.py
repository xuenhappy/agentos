import unittest
from dataclasses import replace
from duty_restore import Cut, Receipt, View, restore

class Duty(unittest.TestCase):
    def setUp(self):
        self.cut = Cut("lock", 40, frozenset({"old"}))
        self.tail = [Receipt("lock", i, kind, key) for i,(kind,key) in enumerate(
            [("issue","31"),("ack","31"),("issue","stop"),("ack","stop"),
             ("commit","curve"),("close","old")],41)]
        self.view = View("lock",46,"isolated","next",frozenset({"31","stop","query"}))
        self.requested = {"31","stop","query","start"}
    def go(self, tail=None, view=None):
        return restore(self.cut,self.tail if tail is None else tail,view or self.view,self.requested)
    def test_past_and_current(self):
        c,v,p,r=self.go()
        self.assertEqual((c.due,c.sent,p,r),({"curve"},{"31","stop"},set(),{"query"}))
        self.assertEqual((v.operator,v.observed),("next","isolated"))
        self.assertEqual(self.cut.due,{"old"})
    def test_idempotence(self):
        result=self.go()
        self.assertEqual(self.go(),result)
        self.assertEqual(restore(result[0],[],self.view,self.requested),result)
    def test_unconfirmed_is_not_new(self):
        c,v,p,r=self.go(self.tail[:3],replace(self.view,seq=43))
        self.assertEqual(p,{"stop"})
        self.assertFalse(r)
    def test_gap_scope_and_stale(self):
        for tail in (self.tail[1:],self.tail[:-1],[replace(self.tail[0],world="other")],
                     self.tail[::-1],[self.tail[0]]*2):
            with self.assertRaises(ValueError): self.go(tail)
        with self.assertRaises(ValueError):self.go(view=replace(self.view,world="other"))
    def test_unknown_and_duplicate(self):
        for kind,key in (("ack","unknown"),("close","unknown"),("issue","31"),("grant","start")):
            with self.assertRaises(ValueError):
                self.go(self.tail+[Receipt("lock",47,kind,key)],replace(self.view,seq=47))
    def test_all_cuts(self):
        target=self.go()
        for n in range(len(self.tail)+1):
            snap=self.go(self.tail[:n],replace(self.view,seq=40+n))[0]
            self.assertEqual(restore(snap,self.tail[n:],self.view,self.requested),target)
