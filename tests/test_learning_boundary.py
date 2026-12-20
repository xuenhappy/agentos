import unittest
from learning_boundary import learn, repeated


class LearningBoundary(unittest.TestCase):
    def test_same_behavior(self):
        i,e=learn(True,False),learn(False,True)
        self.assertEqual(i.trace,e.trace)
        self.assertNotEqual(i.sources,e.sources)
        self.assertEqual((i.correct,i.cost,e.cost),(8,12,16))

    def test_channel(self):
        a,b=learn(False,False),learn(True,True)
        self.assertEqual((a.correct,b.correct),(5,8))
        self.assertEqual(learn(True,True,False).trace,a.trace)

    def test_organization(self):
        self.assertEqual(repeated("explicit"),(108,0,0))
        self.assertEqual(repeated("episode"),(80,7,0))
        self.assertEqual(repeated("skill"),(64,2,0))
        self.assertEqual(repeated("skill",False),(98,1,6))
