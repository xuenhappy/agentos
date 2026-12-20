from dataclasses import replace
import unittest
from loop_residual import State,Feedback,route,demo

class TestLoopResidual(unittest.TestCase):
    def test_episode(self):
        x=demo()
        self.assertEqual([r['priority'] for r in x],[2,5,6,6,1])
        self.assertEqual([r['review'] for r in x],[False,False,False,True,False])
    def test_emergency(self):
        s,r=route(State(),Feedback("e",0,0,0,emergency=True))
        self.assertEqual(r['direct'],["TCE","h"])
        self.assertTrue(r['promote'])
        self.assertEqual((s.permission,s.identity),(0,0))
    def test_duplicate(self):
        x=Feedback("q",2,1,4)
        s,_=route(State(),x)
        self.assertEqual(route(s,x),(s,dict(kind="duplicate")))
        with self.assertRaises(ValueError): route(s,replace(x,observed=3))
    def test_gap(self):
        s,_=route(State(),Feedback("a",0,0,2))
        s,_=route(s,Feedback("b",2,0,2))
        self.assertEqual(s.streak,1)
        with self.assertRaises(ValueError): route(s,Feedback("c",1,1,2))
    def test_hysteresis(self):
        s=State(permission=6,identity=8)
        for i in range(3): s,_=route(s,Feedback(str(i),i,0,2))
        self.assertTrue(s.review)
        s,_=route(s,Feedback("later",6,0,2))
        self.assertEqual((s.streak,s.review,s.permission,s.identity),(1,True,6,8))
        s,r=route(s,Feedback("next",7,0,0))
        self.assertTrue(r['review_ended'])
    def test_validation(self):
        with self.assertRaises(ValueError): route(State(),Feedback("a",0,0,1,risk=2))
        with self.assertRaises(ValueError): route(State(),Feedback("",0,0,1))

