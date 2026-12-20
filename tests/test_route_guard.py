from unittest import TestCase
from route_guard import trial


class RouteTest(TestCase):
    def test_numbers(self):
        for p,s in [('flip',(7,8,0,0,0)),('freeze',(0,8,0,0,0)),('query',(0,2,1,1,0)),('unchecked',(0,1,0,0,1))]:
            r=trial(p)
            self.assertEqual(tuple(r[k] for k in ('changes','active','sent','valid','missed')),s)
    def test_horizon(self):
        for t in range(2,19):
            for a in [None,*range(1,23)]:
                r=trial('query',a,t)
                self.assertEqual(r['missed'],0)
                self.assertEqual(r['valid'],int(a is not None and a<t))
                self.assertEqual(r['valid']+r['transfer'],1)
                self.assertEqual(sum(q['send'] for q in r['trace']),1)
    def test_refusal(self):
        for p,a,h in [('xxx',1,2),('query',False,4),('flip',None,0)]:
            with self.assertRaises(ValueError):trial(p,a,h)
