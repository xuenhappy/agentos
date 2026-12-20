from unittest import TestCase
from curriculum import update,course,sweep


class CurriculumTests(TestCase):
    def test_noncommute(self):
        for i in range(21):
            for j in range(21):
                x,g=i/20,j/20
                self.assertAlmostEqual(update(update(x,0,g),1,g)-update(update(x,1,g),0,g),g*g)

    def test_schedule(self):
        r=course('ABBAABBA')
        self.assertEqual(r['trace'],[['AB',False,1,1],['BA',False,2,2],
                                      ['AB',True,4,3],['BA',True,6,4]])
        self.assertEqual(course('AAAABBBB')['transfer'],2)
        self.assertEqual(course('AAAAAAAA')['practice'],8)

    def test_count(self):
        self.assertEqual(sweep(),[dict(practice=4,transfer=2,count=6),
                                  dict(practice=4,transfer=4,count=32),
                                  dict(practice=6,transfer=4,count=32)])

    def test_invalid(self):
        for w in ['','aa','AC','A']:
            with self.assertRaises(ValueError):
                course(w)
