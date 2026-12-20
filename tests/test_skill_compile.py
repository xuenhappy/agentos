import unittest

from skill_compile import BodySkill, DOMAIN, identify, run, training


class CompilationTest(unittest.TestCase):
    def test_all_states_and_allowed_disturbances(self):
        skill = BodySkill.compile(training())
        self.assertEqual(skill.gain, 1.)
        for x in DOMAIN:
            for d in (-1, 0, 1):
                slow = run(skill, start=x, drift=d, compiled=False)
                fast = run(skill, start=x, drift=d)
                self.assertEqual(slow[:2], fast[:2])
                self.assertEqual(fast[0], "done")
                self.assertEqual(slow[2], 5 * fast[2])

    def test_scope_authority_timeout_and_surprise(self):
        skill = BodySkill.compile(training())
        self.assertEqual(run(skill, permitted=False), ("handoff", [], 0))
        self.assertEqual(run(skill, start=7), ("handoff", [], 0))
        self.assertEqual(run(skill, start=1.5), ("handoff", [], 0))
        outcome, trace, cost = run(skill, drift=3)
        self.assertEqual((outcome, len(trace), cost), ("handoff", 1, 1))
        self.assertEqual(run(skill, limit=1)[0], "timeout")

    def test_unsupported_learning(self):
        for examples in (training()*2, [("a", 1, 0, 1)], [("a", 1, 1, 4)]):
            with self.assertRaises(ValueError):
                BodySkill.compile(examples)
        with self.assertRaises(ValueError):
            identify([("a", 1, 1, float("nan"))])
