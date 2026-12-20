from itertools import combinations_with_replacement
import unittest
from phase_scan import response, robust, cycle


def slow(times, period, busy, work):
    now = 0
    out = []
    for r in times:
        now = max(r, now)
        left = work
        while left:
            if now % period >= busy:
                left -= 1
            now += 1
        out.append(now-r)
    return out


class PhaseScan(unittest.TestCase):
    def test_sweep(self):
        self.assertEqual(cycle(11)['delays'], [7,6,5,4,3,3,3,3,7,7])
        self.assertEqual(robust(0), [2,3,4,5,6,7])
        self.assertEqual(robust(1), [3,4,5,6])

    def test_class(self):
        for d in range(7,37):
            for i in range(10):
                run = cycle(d,i)
                n = run['count']
                self.assertEqual(run['delays']*2, response(range(i,i+d*n*2,d)))
                self.assertEqual(n, len(set((i+d*j)%10 for j in range(10))))

    def test_queued(self):
        for period in range(2,7):
            for busy in range(period):
                for work in (1,3,8):
                    for times in combinations_with_replacement(range(11),3):
                        self.assertEqual(response(times,period,busy,work), slow(times,period,busy,work))

    def test_domain(self):
        for fn,args in [(response,([1,0],)),(response,([0],4,4,1)),
                        (response,([True],)),(cycle,(6,)),(robust,(2,))]:
            with self.assertRaises(ValueError):
                fn(*args)
