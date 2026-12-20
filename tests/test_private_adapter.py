from dataclasses import replace
from tempfile import TemporaryDirectory
import sqlite3
import unittest
import private_adapter as mod


class AdapterTransactions(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path=d.name+"/adapter.db"
        self.db=mod.connect(self.path)
        self.addCleanup(self.db.close)
        self.initial=mod.read(self.db)
        self.proposal=mod.propose(self.initial)

    def test_derivative(self):
        a=mod.propose(self.initial,2).adapter
        self.assertEqual((a.a,a.b),((0.,1.1875),.875))
        self.assertEqual(a.predict((1.,2.),0),1.)
        self.assertEqual(mod.mae(a,mod.NEW),.9609375)
        self.assertLess(mod.mae(self.proposal.adapter,mod.SHIFT),2e-9)
        self.assertEqual(mod.read(self.db),self.initial)

    def test_stale_writer_and_rollback(self):
        other=mod.connect(self.path)
        self.addCleanup(other.close)
        base=mod.read(other)
        self.assertEqual(mod.publish(self.db,self.initial,self.proposal,"train",True),"committed")
        self.assertEqual(mod.publish(other,base,self.proposal,"late",True),"stale")
        self.assertEqual(mod.rollback(self.db,mod.read(self.db),0,"audit",True),"restored")
        self.assertEqual(mod.read(other).adapter,self.initial.adapter)
        self.assertEqual(mod.read(other).generation,2)
        self.assertEqual(mod.publish(other,base,self.proposal,"late",True),"stale")

    def test_failed_insert_rolls_back_pointer(self):
        self.db.execute("""CREATE TRIGGER reject BEFORE INSERT ON versions BEGIN
            SELECT RAISE(ABORT,'test failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            mod.publish(self.db,self.initial,self.proposal,"train",True)
        self.assertEqual(mod.read(self.db),self.initial)

    def test_permission_and_regression(self):
        for c,opt,expected in (
            (self.proposal,dict(allowed=False),"blocked"),
            (self.proposal,dict(allowed=True,cancelled=True),"blocked"),
            (replace(self.proposal,kernel="base2"),dict(allowed=True),"incompatible"),
            (replace(self.proposal,encoding="xy2"),dict(allowed=True),"incompatible"),
            (mod.propose(self.initial,2),dict(allowed=True),"rejected"),
            (replace(self.proposal,adapter=mod.Adapter((.001,1.),2.)),dict(allowed=True),"rejected")):
            self.assertEqual(mod.publish(self.db,self.initial,c,"train",**opt),expected)
        self.assertEqual(mod.read(self.db),self.initial)

    def test_nonfinite_and_budget(self):
        with self.assertRaises(ValueError):
            mod.Adapter((0.,float("inf")))
        with self.assertRaises(ValueError):
            mod.propose(self.initial,65)
