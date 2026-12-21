"""Independent checks for the map example and the synthetic TCE experiment."""
import unittest
from dataclasses import replace
from fractions import Fraction as F
from math import log, sqrt
from unittest.mock import patch

import navigation as nav


class NavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = nav.train()

    def test_task_and_evidence_risks(self):
        def risk(q, p):
            return q*(1-p)**2 + (1-q)*p*p

        q1, q2 = F(19,20), F(13,20)
        task = (q1+q2)/2
        mixed = (task+F(1,5))/2
        self.assertEqual(mixed, F(1,2))
        self.assertEqual(risk(mixed, mixed), F(1,4))
        self.assertEqual(risk(task, task), F(4,25))
        self.assertEqual(risk(1-task, task), F(13,25))
        self.assertAlmostEqual(nav.sigmoid(log(4)), float(task))
        refined = (risk(q1,q1)+risk(q2,q2))/2
        self.assertEqual(refined, F(11,80))
        self.assertEqual(risk(task,task)-refined, ((q1-task)**2+(q2-task)**2)/2)

    def test_gradient_including_saturated_temperature(self):
        batch = nav.split()[0]
        for scale in (.37, 2., -2.):
            w = (.2,-.3,.4,.1,.85,scale)
            _, grad = nav.loss_gradient(w,batch)
            for i in range(6):
                def loss(d):
                    return nav.loss_gradient(w[:i]+(w[i]+d,)+w[i+1:],batch)[0]
                self.assertAlmostEqual(grad[i],(loss(1e-5)-loss(-1e-5))/2e-5,places=7)

    def test_holdout_is_by_dependency_pair(self):
        tr, te = nav.split()
        self.assertEqual((len(tr),len(te)),(20,12))
        self.assertFalse({(s.r,s.b) for s in tr} & {(s.r,s.b) for s in te})
        for actual, expected in zip(self.w, (1,-1,.5,.5,1,log(2))):
            self.assertAlmostEqual(actual,expected,places=8)
        for mode, direction, error in [('static',0,.23804),('temperature',0,.23804),
                                        ('direction',12,.11677),('joint',12,0)]:
            count, err = nav.scores(self.w,mode)
            self.assertEqual(count,direction)
            self.assertAlmostEqual(err,error,places=5)
            if mode=='joint':
                self.assertLess(err,1e-9)

    def test_one_query_two_rounds_no_target_at_runtime(self):
        s = nav.Scene(1,1,1,-1)
        with patch.object(nav,'target',side_effect=AssertionError):
            mid, first, a = nav.step(s,self.w,.5)
            end, second, b = nav.step(mid,self.w,.5)
        self.assertEqual((first,second),('R','B'))
        self.assertEqual(nav.step(end,self.w,0.),(end,None,None))
        self.assertEqual(mid,nav.Scene(0,1,1,1))
        for v, want in [(a,(1.,2.,.731,.622)),(b,(-.5,.5,.378,.269))]:
            q, att, route = nav.apply(v)
            self.assertAlmostEqual(q[0]-q[1],v.alpha)
            for value, ref in zip((v.alpha,v.temperature,att,route),want):
                self.assertAlmostEqual(value,ref,places=3)

    def test_change_goal_then_resume(self):
        s = nav.Scene(1,1,1,-1)
        original = nav.step(s,self.w,.5)
        changed = nav.step(replace(s,goal=-1),self.w,.5)
        self.assertEqual(changed[1],'B')
        self.assertEqual(nav.step(s,self.w,.5),original)
        self.assertNotEqual(nav.step(original[0],self.w,.5)[2],original[2])

    def test_ahc_input_and_permission_are_distinct(self):
        s = nav.Scene(0,1,1,1)
        h = nav.decay(1.,30.,30.)
        self.assertEqual(h,.5)
        alert = replace(s,vigilance=h)
        a = nav.step(s,self.w,.30)
        b = nav.step(alert,self.w,.30)
        self.assertEqual((a[1],b[1]),('B','R'))
        self.assertEqual(a[2].alpha,b[2].alpha)
        self.assertAlmostEqual(b[2].temperature,1/sqrt(2))
        self.assertAlmostEqual(nav.apply(b[2])[2],.330,places=3)
        for state in (s,alert):
            self.assertEqual(nav.step(state,self.w,.30,('B',))[1],'B')
            self.assertEqual(nav.step(state,self.w,.30,()),(state,None,None))
        with self.assertRaises(ValueError):
            nav.loss_gradient(self.w,[alert])

    def test_clipping_and_invalid_inputs(self):
        s = nav.Scene(0,1,1,1)
        for gain, expected in [(20.,.25),(-20.,4.)]:
            self.assertEqual(nav.generate(s,self.w[:-1]+(gain,)).temperature,expected)
        for bad in (-1,1.01,float('nan')):
            with self.assertRaises(ValueError):
                replace(s,vigilance=bad)
        for bad in (float('nan'),0.,-1.):
            with self.assertRaises(ValueError):
                nav.decay(1,1,bad)
        with self.assertRaises(ValueError):
            nav.step(s,self.w,1.)
        with self.assertRaises(ValueError):
            nav.generate(s,self.w[:-1]+(float('inf'),))


if __name__ == '__main__':
    unittest.main()
