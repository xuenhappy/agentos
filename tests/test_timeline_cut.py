import unittest
from dataclasses import replace

from timeline_cut import Entry, Timeline, monday


class CutTest(unittest.TestCase):
    def test_late_correction_and_withdrawal(self):
        log = monday()
        self.assertEqual(log.at(10, 10), ({"door": "clear", "order": "inspect"}, 0))
        self.assertEqual(log.at(10, 32)[0]["alarm"], "gate-3")
        self.assertEqual(log.at(10, 34)[0]["alarm"], "gate-2")
        self.assertNotIn("alarm", log.at(10, 35)[0])
        self.assertNotIn("order", log.at(9, 35)[0])

    def test_revision_precedes_interval_filter(self):
        for stride in (1, 2, 7):
            log = Timeline(stride)
            log.append(Entry("a", 2, 3, 8, 1, "old"))
            log.append(Entry("a", 2, 6, 8, 2, "corrected"))
            self.assertEqual(log.at(4, 8)[0], {})
            self.assertEqual(log.at(6, 8)[0], {"a": "corrected"})

    def test_conflict_idempotence_and_quarantine(self):
        log = Timeline()
        item = Entry("a", 2, 3, 4, 1, "old")
        self.assertTrue(log.append(item))
        self.assertFalse(log.append(item))
        for bad in (replace(item, data="new"), replace(item, key="b", learned=3),
                    replace(item, key="b", source="prediction"),
                    replace(item, revision=3), replace(item, key="b", end=5)):
            with self.assertRaises(ValueError):
                log.append(bad)
        self.assertEqual(log.at(8, 8), ({"a": "old"}, 1))
