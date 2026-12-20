from itertools import product
from unittest import TestCase
from revision_log import Ledger,Proposal,example


class RevisionTest(TestCase):
    def test_conflict_and_recovery(self):
        run=example()
        self.assertEqual([e['result'] for e in run['attempts']],
            ['applied','stale base','replay:applied','no authority'])
        self.assertEqual(run['receipts'],['reboot'])
        last=run['attempts'][-1]
        self.assertEqual((last['spent'],last['value'],last['version']),(2,0,2))

    def test_history(self):
        for path in product('+-rxy',repeat=5):
            log=Ledger()
            for t,a in enumerate(path):
                prior=log.enabled
                if a=='r':
                    log.recover(t,0)
                    self.assertEqual(log.enabled,prior)
                elif a in 'xy':
                    log.govern(t,a=='x')
                else:
                    result=log.submit(t,Proposal(str(t),len(log.revisions)-1,log.epoch,
                                          1 if a=='+' else -1,10))
                    if result=='applied':
                        self.assertTrue(prior)
                        self.assertLessEqual(log.total,4)
                self.assertEqual(sum(abs(x-y) for x,y in zip(log.revisions,log.revisions[1:])),log.total)

    def test_window(self):
        a=Ledger()
        for t in range(4):
            self.assertEqual(a.submit(t, Proposal(str(t),t,0,(-1)**t,11)),'applied')
        self.assertEqual(a.value,0)
        self.assertEqual(a.submit(9,Proposal('b',4,0,1,11)),'rate')
        self.assertEqual(a.submit(10,Proposal('c',4,0,1,11)),'applied')
        self.assertEqual(a.submit(11,Proposal('d',5,0,1,11)),'expired')

    def test_foreign_epoch(self):
        a=Ledger()
        a.govern(1,False)
        a.govern(2,True)
        self.assertEqual(a.submit(2,Proposal('a',0,0,1,10)),'no authority')
        self.assertEqual(a.submit(2,Proposal('a',0,2,1,10)),'name conflict')
        with self.assertRaises(ValueError):
            a.submit(1,Proposal('b',0,2,1,10))
