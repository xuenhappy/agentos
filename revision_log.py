"""Chapter 164. A serialized model of policy revision, epoch checks and recovery."""
from collections import deque
from dataclasses import dataclass, asdict
import json


@dataclass(frozen=True)
class Proposal:
    name: str
    base: int
    epoch: int
    delta: int
    until: int


class Ledger:
    """Trusted caller serializes all methods. Times are nonnegative integer ticks."""
    def __init__(self):
        self.now = self.epoch = self.value = 0
        self.revisions = [0]
        self.receipts = []
        self.decisions = {}
        self.events = deque()
        self.total = 0
        self.enabled = True

    def advance(self, now):
        if type(now) != int or now < self.now:
            raise ValueError('clock')
        self.now = now
        while self.events and self.events[0][0] <= now-10:
            self.total -= self.events.popleft()[1]

    def govern(self, now, enabled):
        if type(enabled) != bool:
            raise ValueError('permission')
        self.advance(now)
        self.epoch += 1
        self.enabled = enabled

    def submit(self, now, p):
        if (not isinstance(p, Proposal) or type(p.name) != str or not p.name or
                any(type(x)!=int for x in (p.base,p.epoch,p.delta,p.until))):
            raise ValueError('invalid proposal')
        self.advance(now)
        if p.name in self.decisions:
            prior, verdict = self.decisions[p.name]
            return 'replay:'+verdict if prior == p else 'name conflict'
        if not self.enabled or p.epoch != self.epoch:
            result = 'no authority'
        elif p.until <= now:
            result = 'expired'
        elif p.base != len(self.revisions)-1:
            result = 'stale base'
        elif abs(p.delta)!=1 or self.total+abs(p.delta) > 4:
            result = 'rate'
        else:
            self.value += p.delta
            self.total += abs(p.delta)
            self.events.append((now,abs(p.delta)))
            self.revisions.append(self.value)
            result = 'applied'
        self.decisions[p.name] = (p,result)
        return result

    def recover(self, now, version):
        """Only the external supervisor may call this method."""
        if type(version)!=int or not 0<=version<len(self.revisions):
            raise ValueError('unknown checkpoint')
        self.advance(now)
        self.total += abs(self.value-self.revisions[version])
        self.events.append((now,abs(self.value-self.revisions[version])))
        self.value = self.revisions[version]
        self.revisions.append(self.value)
        self.epoch += 1


def example():
    log = Ledger()
    attempts = []
    def attempt(t,p):
        result = log.submit(t,p)
        attempts.append(dict(time=t, proposal=asdict(p), result=result,
                             version=len(log.revisions)-1, value=log.value,
                             epoch=log.epoch, authorized=log.enabled, spent=log.total))
    first = Proposal('a',0,0,1,12)
    attempt(1,first)
    attempt(2,Proposal('b',0,0,1,12))
    attempt(3,first)
    log.receipts.append('reboot')
    log.govern(4,False)
    log.recover(5,0)
    attempt(6,Proposal('c',2,2,1,12))
    return dict(attempts=attempts, receipts=log.receipts)


if __name__=='__main__':
    print(json.dumps(example(),indent=2))
