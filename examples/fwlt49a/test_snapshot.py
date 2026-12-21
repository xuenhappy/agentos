import unittest
from dataclasses import replace
from math import log

from snapshot import AHC, SPC, Episode, Scope, capture


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.scope = Scope('甲','送货',2)
        self.s = SPC(self.scope,0,5,6,'消息三','桥七',1)
        self.a = AHC(self.scope,2,4,1.,4.)
        self.e = Episode(self.scope,'签收','甲站',3,9,5,'消息三','R')
        self.w = (1.,-1.,.5,.5,1.,log(2))

    def read(self, at=8, *records):
        return capture(self.scope,1,at,self.s,self.a,5,paid_reads=records)

    def test_late_receipt_cannot_influence_this_tick(self):
        first = self.read(8,self.e)
        self.assertEqual(first,self.read())
        self.assertEqual(first.scene.vigilance,.5)
        self.assertGreater(first.propose(self.w).alpha,0)
        second = self.read(9,self.e,self.e)
        self.assertEqual(second.preread,(self.e,))
        self.assertLess(second.propose(self.w).alpha,0)
        self.assertGreater(self.read(9).propose(self.w).alpha,0)

    def test_comparison_does_not_accumulate_stress_or_invent_evidence(self):
        first = self.read()
        self.assertEqual(len({first.propose(self.w) for _ in range(5)}),1)
        self.assertEqual(first.scene.vigilance,.5)
        self.assertEqual(first.preread,())
        self.assertEqual(first.scene.r,1)

    def test_scope_version_branch_and_key(self):
        for wrong in [replace(self.e,scope=replace(self.scope,subject='乙')),
                      replace(self.e,scope=replace(self.scope,goal_version=1)),
                      replace(self.e,version=4), replace(self.e,key='消息二'),
                      replace(self.e,branch='B'), replace(self.e,source='')]:
            self.assertEqual(self.read(9,wrong),self.read(9))
        with self.assertRaises(ValueError):
            self.read(9,self.e,replace(self.e,key='消息二'))

    def test_missing_or_future_readings_require_fallback(self):
        for s,a in [(replace(self.s,missing=('cue',)),self.a),
                    (replace(self.s,published=9),self.a),
                    (self.s,replace(self.a,published=10)),
                    (self.s,replace(self.a,scope=replace(self.scope,task='巡检')))]:
            with self.assertRaises(ValueError):
                capture(self.scope,1,8,s,a,5)


if __name__ == '__main__':
    unittest.main()
