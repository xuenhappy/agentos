import unittest
from loop_contract import step,trace,compare
class TestLoopContract(unittest.TestCase):
    def test_sparse(self):
        self.assertEqual(compare("sparse"),dict(checked=600,state_mismatch=0,emit_mismatch=0,witness=None))
    def test_inplace(self):
        d=compare("inplace")
        self.assertEqual((d["state_mismatch"],d["emit_mismatch"]),(320,10))
    def test_timings(self):
        self.assertEqual([x['emit'] for x in trace("dense")],[False,True,True,False])
        self.assertEqual([x['emit'] for x in trace("inplace")],[True,True,False,False])
        self.assertEqual(trace("dense"),trace("sparse"))
    def test_gates(self):
        for i in range(3):
            args=[True]*3
            args[i]=False
            self.assertFalse(step((2,2),0,*args)[1])
    def test_saturation(self):
        self.assertEqual(step((2,-2),1,True,True,True),((2,2),True))
        self.assertEqual(step((-2,1),-1,True,True,True),((-2,-2),False))
    def test_invalid(self):
        with self.assertRaises(ValueError): step((3,0),1,True,True,True)
        with self.assertRaises(ValueError): step((0,0),0,True,True,True,"none")

