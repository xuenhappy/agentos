"""A Linux-hosted child process and simulated device, without external effects."""
import json
import os
import subprocess
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Receipt:
    subject: str
    epoch: int
    action: int
    observed: bool
    result: str
    pid: int


@dataclass
class Service:
    subject: str = "A"
    epoch: int = 0
    revision: int = 0
    healthy: bool = False
    tick: int = 0
    pending: tuple | None = None
    confirmed: int = 0

    def reset(self):
        self.epoch += 1
        self.revision = 0
        self.healthy = False

    def attach(self, epoch, revision):
        if epoch != self.epoch or revision != 3:
            return False
        self.revision = revision
        return True

    def issue(self, host, grant, safe):
        if not host or not grant or not safe:
            return "deny"
        if not self.healthy or self.revision != 3:
            return "wait"
        if self.pending is not None:
            return "query"
        self.tick += 1
        self.pending = (self.subject, self.epoch, self.tick)
        return "send"

    def receive(self, r):
        if r.subject != self.subject or r.epoch != self.epoch:
            return "stale"
        if self.pending != (r.subject, r.epoch, r.action):
            return "unmatched"
        if not r.observed:
            return "pending"
        self.pending = None
        if r.result != "closed":
            return "mismatch"
        self.confirmed += 1
        return "confirmed"


def child_readback(request):
    raw = subprocess.check_output([sys.executable, __file__, "child", json.dumps(request)],
                                  timeout=10, text=True)
    return Receipt(**json.loads(raw))


def demo():
    s = Service()
    s.reset()
    s.attach(1, 3)
    s.healthy = True
    print(s.issue(True, True, True))
    old = child_readback(s.pending)
    s.reset()
    print(s.receive(old), s.issue(True, True, True))
    s.attach(2, 3)
    print(s.issue(True, True, True))
    s.healthy = True
    print(s.issue(True, True, True))
    print("pending", s.pending, "confirmed", s.confirmed)
    print("child separate", old.pid != os.getpid())


if __name__ == "__main__":
    if sys.argv[1:2] == ["child"]:
        request = json.loads(sys.argv[2])
        print(json.dumps(asdict(Receipt(*request, True, "closed", os.getpid()))))
    else:
        demo()
