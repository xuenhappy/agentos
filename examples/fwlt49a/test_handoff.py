"""跨阶段恢复、交样去重和独立证据门槛。"""
from dataclasses import replace
import unittest

from handoff import BOOK, GROUPS, Rule, prepare, replay, resume, revise


class TestHandoff(unittest.TestCase):
    def test_independent_replays(self):
        expected = [(4, 4, 0, 4), (0, 0, 0, 0), (0, 0, 0, 4),
                    (4, 3, 0, 4), (3, 3, 0, 4), (4, 3, 0, 4)]
        self.assertEqual([replay(name)[0] for name in GROUPS], expected)

    def test_all_four_boundaries(self):
        work = {"finalized": 0}
        for year in range(1, 5):
            cp, office = prepare(year)
            self.assertEqual(cp.finalized, work["finalized"])
            work["旧草稿"] = object()
            result = resume(work, office, cp, Rule())
            self.assertEqual(office.calls, ["送审", "查回执", "交样"])
            self.assertTrue(result.delivered)
            self.assertEqual(work, {"finalized": year, "next_year": year+1})
        self.assertEqual(work["next_year"], 5)

    def test_scope_and_version(self):
        cp, office = prepare(1)
        for wrong in (("作者乙", BOOK[1]), (BOOK[0], "书稿乙")):
            work = {"旧草稿": 123}
            self.assertFalse(resume(work, office, cp, Rule(), scope=wrong).confirmed)
            self.assertFalse(work)
        self.assertEqual(office.calls, ["送审"])
        for bad_rule in (None, Rule(version=2), Rule(scope=("作者乙", BOOK[1]))):
            self.assertFalse(resume({}, office, cp, bad_rule).confirmed)
        self.assertEqual(office.calls, ["送审"] + ["查回执"]*3)

    def test_mismatched_receipt(self):
        cp, office = prepare(3)
        key = (BOOK, cp.review_key)
        receipt = office.receipts[key]
        for changes in ({"year": 1}, {"scope": ("作者乙", BOOK[1])},
                        {"review_key": "Q00"}, {"result": "未决"}):
            office.receipts[key] = replace(receipt, **changes)
            result = resume({}, office, cp, Rule())
            self.assertEqual(result.state, "待核回执")
        self.assertFalse(office.deliveries)

    def test_no_resubmission_or_duplicate_delivery(self):
        cp, office = prepare(2)
        key = (BOOK, cp.review_key)
        receipt = office.receipts.pop(key)
        self.assertFalse(resume({}, office, cp, Rule()).confirmed)
        office.receipts[key] = receipt
        self.assertTrue(resume({}, office, cp, Rule(), today=cp.deadline).delivered)
        self.assertEqual(resume({}, office, cp, Rule()).state, "已交样")
        self.assertEqual(office.calls.count("送审"), 1)
        self.assertEqual(office.calls.count("交样"), 1)

    def test_commitment_and_progress_are_separate(self):
        cp, office = prepare(3)
        for kwargs, expected in (({"today": cp.deadline+1}, "待续约"),
                                 ({"permitted": False}, "待授权")):
            work = {}
            result = resume(work, office, cp, Rule(), **kwargs)
            self.assertEqual(result.state, expected)
            self.assertEqual(work["finalized"], 3)
            self.assertFalse(result.delivered)
            self.assertIsNone(result.evidence)
        self.assertEqual(office.calls, ["送审", "查回执", "查回执"])

    def test_two_independent_events(self):
        current = Rule()
        records = [r.evidence for r in replay("完整三相")[1] if r.evidence]
        self.assertEqual([e.year for e in records], [2, 4])
        a, b = records
        for other in (a, replace(b, year=a.year), replace(b, origin=a.origin),
                      replace(b, version=0), replace(b, scope=("作者甲", "书稿乙"))):
            self.assertEqual(revise(current, [a, other]), current)
        new = revise(current, records)
        self.assertEqual(new, replace(current, version=2, remind_days=3))
        self.assertEqual(revise(new, records), new)
        self.assertEqual(current.remind_days, 1)


if __name__ == "__main__":
    unittest.main()
