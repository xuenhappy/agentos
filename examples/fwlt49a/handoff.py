"""五年书稿的四次年界回放。只有情景检查点、结构规则和独立的编辑部记录能跨越清空。"""
from dataclasses import dataclass, replace
from itertools import combinations

BOOK = ("作者甲", "书稿甲")
# 仅供制备试验。恢复过程不读这张表，也没有按年号推断送审号的接口。
FIXTURES = (("Q74", "P52"), ("Q19", "P07"), ("Q86", "P39"), ("Q25", "P66"))


@dataclass(frozen=True)
class Rule:
    scope: tuple = BOOK
    version: int = 1
    approval: str = "审定"
    remind_days: int = 1


@dataclass(frozen=True)
class Episode:
    scope: tuple
    version: int
    year: int
    finalized: int
    review_key: str
    proof_key: str
    deadline: int  # 以本次重启日为第 0 日，截止日含当天


@dataclass(frozen=True)
class Receipt:
    scope: tuple
    year: int
    review_key: str
    result: str
    origin: str  # 编辑部标明的延迟事件源。同一事故的多条记录共用一项。


@dataclass(frozen=True)
class Evidence:
    scope: tuple
    version: int
    year: int
    origin: str


@dataclass(frozen=True)
class Result:
    state: str
    confirmed: bool = False
    delivered: bool = False
    evidence: Evidence | None = None


class EditorialOffice:
    """外部账本。按送审号查询，不提供全量扫描，交样按承诺号去重。"""
    def __init__(self):
        self.receipts = {}
        self.deliveries = set()
        self.calls = []

    def submit(self, receipt):
        self.calls.append("送审")
        self.receipts[receipt.scope, receipt.review_key] = receipt

    def query(self, scope, key):
        self.calls.append("查回执")
        return self.receipts.get((scope, key))

    def deliver(self, scope, key):
        self.calls.append("交样")
        self.deliveries.add((scope, key))


def prepare(year, expiry=False):
    """第 i 年末送出第 i 篇。回执留在编辑部，本地尚未确认。"""
    if year not in range(1, 5):
        raise ValueError("五年只有四个年界")
    deadline = -1 if expiry else (1 if year in (2, 4) else 5)
    episode = Episode(BOOK, 1, year, year-1, *FIXTURES[year-1], deadline)
    office = EditorialOffice()
    office.submit(Receipt(BOOK, year, episode.review_key, "审定", f"事件-{year}"))
    return episode, office


def resume(work, office, checkpoint, rule, *, scope=BOOK, today=0, permitted=True):
    """每次都销毁旧草稿。核销送审和执行交样使用两套判据。"""
    work.clear()
    cp = checkpoint
    if cp is None or cp.scope != scope or cp.finalized + 1 != cp.year:
        return Result("待定位")
    # 先取得原始回执。没有结构规则时，只能保留待核的原始事实。
    receipt = office.query(scope, cp.review_key)
    if rule is None or rule.scope != scope or rule.version != cp.version:
        return Result("待核规则")
    if (receipt is None or receipt.scope != scope or receipt.year != cp.year
            or receipt.review_key != cp.review_key or receipt.result != rule.approval):
        return Result("待核回执")
    work.update(finalized=cp.year, next_year=cp.year+1)
    if (scope, cp.proof_key) in office.deliveries:
        return Result("已交样", True)
    if today > cp.deadline:
        return Result("待续约", True)
    if not permitted:
        return Result("待授权", True)
    office.deliver(scope, cp.proof_key)
    evidence = None
    if cp.deadline - today <= rule.remind_days:
        evidence = Evidence(scope, rule.version, cp.year, receipt.origin)
    return Result("新交样", True, True, evidence)


def revise(rule, log):
    """一次受限的修改。两条记录必须同时跨年且来自不同事件。"""
    if rule.remind_days != 1:
        return rule
    matched = [e for e in log if e and e.origin and e.scope == rule.scope
               and e.version == rule.version]
    for a, b in combinations(matched, 2):
        if a.year != b.year and a.origin != b.origin:
            return replace(rule, version=rule.version+1, remind_days=3)
    return rule


GROUPS = ("完整三相", "无情景", "无结构", "第三次过期", "第三次缺回执", "第三次撤权")


def replay(group):
    if group not in GROUPS:
        raise ValueError(group)
    log = []
    duplicates = 0
    queries = 0
    for i in range(1, 5):
        cp, office = prepare(i, expiry=group == "第三次过期" and i == 3)
        if group == "第三次缺回执" and i == 3:
            office.receipts.clear()
        work = {"草稿": f"第{i}篇", "旧进度": i-1}
        answer = resume(work, office, None if group == "无情景" else cp,
                        None if group == "无结构" else Rule(),
                        permitted=not (group == "第三次撤权" and i == 3))
        log.append(answer)
        duplicates += office.calls.count("送审") - 1
        queries += office.calls.count("查回执")
    return (sum(r.confirmed for r in log), sum(r.delivered for r in log),
            duplicates, queries), log


if __name__ == "__main__":
    print("实验组    确认进度  按期交样  重复送审  查询回执")
    for label in GROUPS:
        print(label, *replay(label)[0])
    outcomes = replay("完整三相")[1]
    second, fourth = outcomes[1].evidence, outcomes[3].evidence
    for records in ([second], [second, second], [second, fourth]):
        print([s.year for s in records], "提醒提前量", revise(Rule(), records).remind_days, "天")
