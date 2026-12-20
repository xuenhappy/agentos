"""标准库测试，验证有限枚举、代数恒等式与原始结果表。"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import unittest

from check_records import verify
from fwlt49a import (COST, bayes_bounds, conditional_policy, decision_table, encode,
                     error_ratio, outcomes, path_budget, reveals, reverse_pair, samples,
                     split, try_repair)


class TestFWLT49A(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train, cls.hold = split()
        cls.table = decision_table(cls.train, cls.hold)

    def test_split(self):
        self.assertEqual((len(self.train), len(self.hold)), (192, 64))
        self.assertEqual(set(self.train + self.hold), set(product(range(4), repeat=4)))
        for part in [self.train, self.hold]:
            for row in part:
                for shift in range(4):
                    self.assertIn(tuple(x ^ shift for x in row), part)
            for q in range(4):
                self.assertEqual(Counter(row[q] for row in part),
                                 {x: len(part)//4 for x in range(4)})

    def test_information(self):
        for b in (0, 1):
            self.assertEqual(len({encode(x, b) for x in range(4)}), 4)
        self.assertEqual(len(list(samples(self.hold))), 4096)
        self.assertEqual(sum(w for _, _, w in outcomes(self.hold)), 16384)
        self.assertEqual(bayes_bounds(self.hold), (F(5, 8), F(1, 4)))

    def test_control(self):
        self.assertEqual(self.table["解析规则"], (F(13, 16), F(3, 8), F(121, 160)))
        self.assertEqual(self.table["条件频率"], self.table["解析规则"])
        self.assertEqual(self.table["解析规则"][2] - self.table["只按提示"][2], COST/8)
        self.assertEqual(self.table["事后上限"], (F(1), F(3, 8), F(151, 160)))
        self.assertFalse(any(conditional_policy(self.train, F(1, 2)).values()))

    def test_reverse(self):
        self.assertEqual(reveals(F(1, 2), 0), F(1, 2))
        self.assertEqual(reveals(1, F(1, 2)), 1)
        with self.assertRaises(ValueError):
            reveals(1, 1)
        with self.assertRaises(ValueError):
            reveals(0, F(1, 2))
        for a, b, c, d in product((F(0), F(1, 2), F(1)), repeat=4):
            self.assertEqual(reverse_pair(a, b, c, d), (2*a*b+a*c+b*d)/4)
        # 仅允许 00、11 时，各槽的边际等概率。分先后揭开时，第二槽完全服从第一槽。
        one_valid = reverse_pair(F(1, 2), F(1, 2), 1, 1)
        self.assertEqual(1 - 2*one_valid, F(1, 4))

    def test_prediction(self):
        self.assertEqual(error_ratio([1, 3], [1, 1], [0, 0]), F(2, 5))
        with self.assertRaises(ValueError):
            error_ratio([0, 0], [1, 2], [0, 0])
        self.assertEqual(path_budget([2]*4, [F(1, 100)]*4),
                         [F(i, 100) for i in (1, 3, 7, 15)])
        with self.assertRaises(ValueError):
            path_budget([1, 2], [0])

    def test_local_repair(self):
        pair = 7, (1, 1)
        check = lambda y: y == (1, 0)
        self.assertEqual(try_repair(6, pair, 1, 0, check), pair)  # 版本已过期
        self.assertEqual(try_repair(7, pair, 0, 0, check), pair)  # 联合验证拒绝
        self.assertEqual(try_repair(7, pair, 1, 2, check), pair)  # 非法取值
        self.assertEqual(try_repair(7, pair, 1, 0, check), (8, (1, 0)))
        self.assertEqual(pair, (7, (1, 1)))

    def test_records(self):
        data = verify()
        self.assertEqual(sum(len(g) for g in data.values()), 31)
        self.assertEqual(sum(len(row) for g in data.values() for row in g.values()), 106)
        policy = {"固定零": "always0", "固定一": "always1", "只按提示": "hint",
                  "条件频率": "predict", "解析规则": "direct", "事后上限": "oracle"}
        for key, label in policy.items():
            for value, field in zip(self.table[key], ("success", "use1", "utility")):
                self.assertAlmostEqual(float(value), data["control"][label][field], places=14)
        self.assertEqual(data["none"]["mix"]["sequential"], F(5, 8))
        self.assertEqual(data["film"]["mix"]["no_recall"], F(1, 4))


if __name__ == "__main__":
    unittest.main()
