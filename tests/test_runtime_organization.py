import unittest
from runtime_organization import TRANSITIONS,measures,update

class OrganizationChecks(unittest.TestCase):
    def test_metrics(self):
        values=measures([.75]*4,[(0,1,1),(1,2,1),(2,3,1),(3,0,-1)],4,[.9,.1])
        self.assertEqual(values[:3],(.75,.5,.25))
        self.assertAlmostEqual(values[3],.5310044064)
        self.assertEqual(measures([0],[],1,[1]),(0,None,None,1.))
        self.assertRaises(ValueError,measures,[0],[(0,0,1)],1,[1])

    def test_belief(self):
        p=(.2,)*5
        pred,tag=update(p,TRANSITIONS,None)
        self.assertEqual(tag,"missing")
        self.assertAlmostEqual(pred[1],.286)
        out,tag=update(p,TRANSITIONS,(.05,.7,.05,.15,.05))
        self.assertAlmostEqual(sum(out),1)
        self.assertEqual(max(range(5),key=out.__getitem__),1)
        self.assertEqual(update(p,TRANSITIONS,[0]*5),(pred,"unsupported"))

    def test_shape(self):
        self.assertRaises(ValueError,update,[.5,.5],[(1,0)],None)
        self.assertRaises(ValueError,update,[1],[(1,)],[float("nan")])
        self.assertRaises(ValueError,update,[1],[(.9,)],None)
