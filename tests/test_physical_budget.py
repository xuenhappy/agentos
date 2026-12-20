from physical_budget import BASE,Job,Adapt,response,describe
import unittest


class BudgetTest(unittest.TestCase):
    def test_response(self):
        self.assertEqual(response(BASE),{"protection":(40,"pass"),"loop":(220,"pass"),
                                        "predict":(820,"pass")})
        self.assertEqual(response((BASE[0],Job("loop",180,500,400,170)))["loop"],(430,"reject"))
        with self.assertRaises(RuntimeError):
            response(BASE,1)
        with self.assertRaises(ValueError):
            response([Job("bad",1,1,2)])

    def test_tail(self):
        self.assertEqual(describe([100]*999+[1100],400),(101.,100,100,1100,1000,.001))
        self.assertEqual(describe([100,400],400)[-1],0.)

    def test_adapt(self):
        a=Adapt()
        p=[a.theta]+[a.update(1,1.4)[0] for _ in range(6)]
        for v,w in zip(p,(1,1.08,1.15,1.15,1.15,1.2,1.2)):
            self.assertAlmostEqual(v,w)
        self.assertAlmostEqual(a.update(1,0,False)[0],1.2)
        for _ in range(60):
            p.append(a.update(1,.1)[0])
        self.assertTrue(all(.8<=x<=1.2 for x in p))
        with self.assertRaises(ValueError):
            a.update(0,float("nan"))
