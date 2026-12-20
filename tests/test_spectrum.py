import json, math, unittest
from pathlib import Path
import spectrum as s

class TestChapters67(unittest.TestCase):
    def test_error_against_closed(self):
        for c in (.8,1,1.2):
            for n in (0,1,10,60):
                closed=c**n*.02+.01*(n if c==1 else (c**n-1)/(c-1))
                self.assertAlmostEqual(s.propagated_error(c,.01,n,.02),closed)
    def test_tube(self):
        for t in (0,.25,.5,1.,10.,1e3):
            self.assertLessEqual(s.worst_tracking(2,1.5,.5,t,1),1)
        self.assertAlmostEqual(s.worst_tracking(2,2,.5,math.log(5)/2),1)
        self.assertGreater(s.worst_tracking(2,2,.5,.81),1)
        with self.assertRaises(ValueError):s.worst_tracking(0,2,1,1)
    def test_projection(self):
        for p,want in zip(s.path(2.25)[2],(2.25,.615,.455)):self.assertAlmostEqual(p,want)
        for j in range(1025):
            t=j/256
            c,m,p=s.path(t)
            self.assertAlmostEqual(math.dist(m,p),.05+.18*max(0,1-t/2))
    def test_crossings(self):
        self.assertEqual(s.sampled_crossings([0]+[2]*10+[0]*89,1),1)
        self.assertEqual(s.sampled_crossings([0,2]*10+[0]*80,1),10)
        self.assertEqual(s.sampled_crossings([2,2,0,1],1),0)
    def test_hysteresis(self):
        r=s.Review()
        for v in [.6,.3]*5:
            self.assertEqual(r.step([v]*5),('local',0))
        for v in [.6,.6]:r.step([v]*5)
        self.assertEqual(r.mode,'escalated')
        r.step([.6]*5,'learn')
        self.assertEqual(r.step([.1]*5,'reject'),('recovery',0))
        for _ in range(2):self.assertEqual(r.step([.1]*5),('recovery',0))
        self.assertEqual(r.step([.1]*5),('local',0))
    def test_urgent(self):
        r=s.Review()
        self.assertEqual(r.step([2,-2,2,-2,0]),('escalated',0))
        r.step([.6]*5,'learn')
        self.assertEqual(r.step([.1]*5,'pass',True),('escalated',0))
        with self.assertRaises(ValueError):r.step([.1]*5,'pass')
        r.step([.1]*5,'resume')
        self.assertEqual(r.step([float('nan')]*5),('escalated',0))
        self.assertEqual(r.step([]),('escalated',0))
    def test_fixture(self):
        frozen=json.loads(Path('examples/spectrum.json').read_text())
        self.assertEqual(json.loads(json.dumps(s.demo())),frozen)
        self.assertEqual(frozen['history'][-1],['local',1])
