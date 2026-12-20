import unittest
from adaptation_probe import panel,compare,demo,recovery,predict,fit

class GrowthTests(unittest.TestCase):
    def test_rates(self):
        r=demo()
        self.assertEqual([a["correct"] for a in r["transfer"]],[4,4,0,8])
        self.assertEqual([a["correct"] for a in r["stable"]],[4,4,8,8])
        self.assertEqual([a["correct"] for a in r["wrong"]],[4,4,8,0])
        self.assertEqual([a["learn"] for a in r["stable"]],[0,16,32,48])
        self.assertEqual([a["online"] for a in r["stable"]],[8,8,16,24])
    def test_policy(self):
        p,_=fit(3,panel("train",0),panel("cal",1))
        for row in panel("unseen"):
            self.assertEqual(predict(p,row.channels,row.mode,row.shifted),row.answer)
    def test_permutation(self):
        x,y,z=panel("x",0),panel("y",1),panel("z")
        self.assertEqual(compare(x,y,z),compare(x[::-1],y[::-1],z[::-1]))
    def test_no_leak(self):
        x,y,z=panel("x",0),panel("y",1),panel("z")
        for a,b,c in [(x,x,z),(x,y,x),(x*2,y,z),([],y,z)]:
            with self.assertRaises(ValueError):compare(a,b,c)
    def test_budget(self):
        with self.assertRaises(ValueError):
            compare(panel("x",0)+panel("xx",0),panel("y",1),panel("z"))
    def test_recovery(self):
        self.assertEqual(recovery([3,8,7,8,9]),{"entry":3,"confirmed":4})
        self.assertIsNone(recovery([3,8,7,8,7]))
        with self.assertRaises(ValueError):recovery([1],hold=0)

