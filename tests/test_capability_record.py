from capability_record import Event,Certificate,evidence,screen,odds_update,example
from itertools import product
from unittest import TestCase


class Capability(TestCase):
    def test_closed(self):
        r=example()
        self.assertEqual(r['lab'],dict(weight=3,closed=2,assisted=1,rate=2/3))
        self.assertIsNone(r['home']['rate'])
        self.assertAlmostEqual(r['after_failure'],4/9)
        self.assertEqual([d for d,k in r['screen'].items() if k['mismatched']],['move'])

    def test_group(self):
        row=Event('x','lab',0,False,True)
        self.assertEqual(evidence([row]*10,'lab',10,10)['weight'],.5)
        with self.assertRaises(ValueError):
            evidence([row,Event('x','lab',0,True,True)],'lab',10,10)
        with self.assertRaises(ValueError):
            evidence([Event('f','lab',20,True,True)],'lab',10,10)

    def test_odds(self):
        for i,j,k in product(range(11),repeat=3):
            if i*j+(10-i)*k:
                self.assertAlmostEqual(odds_update(i/10,j/10,k/10),i*j/(i*j+(10-i)*k))
            else:
                with self.assertRaises(ValueError):
                    odds_update(i/10,j/10,k/10)

    def test_expiry(self):
        papers=[Certificate('X',2,(('v','1'),)),Certificate('Y',3,(('c','4'),))]
        check=screen(papers,{'v':'1'},2)
        self.assertTrue(check['X']['expired'])
        self.assertFalse(check['Y']['expired'])
        self.assertEqual(check['Y']['mismatched'],['c'])
        with self.assertRaises(ValueError):
            screen(papers*2,{},1)
