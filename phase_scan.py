"""Chapter 163. Integer-time preemptive service with a periodic foreground job."""
from math import gcd
import json


def response(times, period=10, busy=4, work=3):
    if any(type(v) != int for v in (period, busy, work)) or not (0 <= busy < period and work > 0):
        raise ValueError('invalid timing')
    end = 0
    prior = -1
    delays = []
    for t in times:
        if type(t) != int or t < 0 or t < prior:
            raise ValueError('need ordered integer releases')
        start = max(end, t)
        phase = start % period
        start += max(0, busy - phase)
        room = period - start % period
        gaps = (max(0, work - room) + period-busy-1) // (period-busy)
        end = start + work + gaps * busy
        delays.append(end-t)
        prior = t
    return delays


def cycle(delta, initial=0):
    if type(delta) != int or delta < 7:
        raise ValueError('only isolated jobs with gap >= 7')
    n = 10 // gcd(delta, 10)
    delays = response(initial+i*delta for i in range(n))
    return dict(step=delta, initial=initial, delays=delays,
                late=sum(x>5 for x in delays), count=n)


def robust(jitter):
    if type(jitter) != int or not 0 <= jitter <= 1:
        raise ValueError('prove no queuing before extending the jitter bound')
    costs = [response([i])[0] for i in range(10)]
    return [i for i in range(10)
            if max(costs[(i+j)%10] for j in range(-jitter,jitter+1)) <= 5]


if __name__ == '__main__':
    print(json.dumps(dict(safe=robust(0), robust=robust(1),
        runs=[cycle(d,i) for d in (10,11,12,15,20) for i in (0,3,4)]), indent=2))
