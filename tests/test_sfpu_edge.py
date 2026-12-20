from sfpu_edge import Frame,Target,Edge,reflex
from dataclasses import replace
import unittest


class EdgeTest(unittest.TestCase):
    def setUp(self):
        self.g=Edge("A",{"B":1,"C":1},Target(7,0,10,.82,.13,1))
        self.b=Frame("B",1,20,0,4,2,7,0,.2,.04)

    def test_relay(self):
        b=self.b
        self.assertEqual(self.g.receive(b,0),"accepted")
        self.assertEqual(self.g.receive(b.relay(),0),"old")
        self.assertEqual(self.g.receive(replace(b,origin="A"),0),"echo")
        self.assertIsNone(b.relay().relay().relay())
        self.assertEqual(self.g.receive(replace(b,birth=3,end=7,seq=19),4),"old")
        self.assertIsNone(self.g.sense(4,0,0,.3))

    def test_version(self):
        for kw,why in ((dict(epoch=2),"version"),(dict(hops=5),"invalid"),
                (dict(z=float("nan")),"invalid"),(dict(generation=2),"unknown"),
                (dict(end=5),"expired")):
            self.assertEqual(self.g.receive(replace(self.b,**kw),0),why)
        self.assertIsNone(self.g.sense(0,0,0,.3))
        with self.assertRaises(ValueError):
            self.g.tick(-1)

    def test_output(self):
        self.g.receive(self.b,0)
        self.g.receive(replace(self.b,origin="C",x=1,z=.8,variance=.09),0)
        s=self.g.sense(0,0,0,.3)
        self.assertEqual(s.xy,(.82,.13))
        self.assertAlmostEqual(s.dz,.3)
        self.assertAlmostEqual(s.variance,1/36)
        self.assertAlmostEqual(s.cost,.38965)
        self.assertEqual(s.expiry,4)
        self.assertIsNone(self.g.sense(4,0,0,.3))

    def test_no_control(self):
        self.assertEqual(reflex("collision",True,True,True),"request_stop")
        self.assertIsNone(reflex("go_north",True,True,True))
        self.assertIsNone(reflex("collision",True,False,True))
