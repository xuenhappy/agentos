"""Two cutoffs, append-only revisions and sparse checkpoints. No external packages."""
from bisect import bisect_right
from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    key: str
    start: int
    end: int
    learned: int
    revision: int
    data: str
    withdrawn: bool = False
    source: str = "receipt"


class Timeline:
    def __init__(self, stride=2):
        if type(stride) is not int or stride <= 0:
            raise ValueError("invalid checkpoint interval")
        self._stride = stride
        self._now, self._seen = {}, {}
        self._times, self._deltas, self._cuts = [], [], [{}]

    def append(self, item):
        token = item.key, item.revision
        if token in self._seen:
            if self._seen[token] != item:
                raise ValueError("conflicting version")
            return False
        if item.source != "receipt" or not item.key:
            raise ValueError("only observed episodes can enter this log")
        if not item.start < item.end <= item.learned:
            raise ValueError("unclosed episode")
        if self._times and item.learned < self._times[-1]:
            raise ValueError("cannot backdate knowledge")
        old = self._now.get(item.key)
        if item.revision != (old.revision + 1 if old else 1):
            raise ValueError("revision gap")
        self._seen[token] = self._now[item.key] = item
        self._times.append(item.learned)
        self._deltas.append(item)
        if len(self._deltas) % self._stride == 0:
            self._cuts.append(dict(self._now))
        return True

    def at(self, through, known):
        """Return completed episodes, plus the number of deltas replayed."""
        n = bisect_right(self._times, known)
        checkpoint, extra = divmod(n, self._stride)
        rows = dict(self._cuts[checkpoint])
        for item in self._deltas[n - extra:n]:
            rows[item.key] = item
        return ({k: v.data for k, v in rows.items()
                 if not v.withdrawn and v.end <= through}, extra)


def monday():
    log = Timeline()
    for row in (Entry("door", 8, 9, 9, 1, "clear"),
                Entry("order", 9, 10, 10, 1, "inspect"),
                Entry("alarm", 7, 8, 32, 1, "gate-3"),
                Entry("alarm", 7, 8, 34, 2, "gate-2"),
                Entry("alarm", 7, 8, 35, 3, "", True)):
        log.append(row)
    return log


if __name__ == "__main__":
    history = monday()
    for cutoff in (10, 32, 34, 35):
        print(cutoff, *history.at(10, cutoff))
