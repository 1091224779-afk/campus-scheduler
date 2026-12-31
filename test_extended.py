"""扩展课程和边界条件回归测试。"""
from pathlib import Path
import unittest
from engine import parse, solve

DATA = Path(__file__).with_name("example_extended.txt").read_text(encoding="utf-8")


def sample(name, slot, required=True):
    return f'course("{name}","教师","教室",2,8,{required},"{slot}")'


class ExtendedTests(unittest.TestCase):
    def test_required(self):
        src = sample("甲", 12) + "\n" + sample("乙", 13)
        result = solve(src, 0, 4)
        self.assertEqual(result["stats"]["feasible"], 1)
        self.assertEqual(result["plans"][0]["credits"], 4)

    def test_optional(self):
        src = sample("甲", 12, False) + "\n" + sample("乙", 13, False)
        result = solve(src, 0, 2)
        self.assertEqual([p["credits"] for p in result["plans"]], [2, 2, 0])

    def test_insufficient(self):
        result = solve(sample("甲", 12), 3, 5)
        self.assertFalse(result["plans"])
        self.assertGreater(result["stats"]["credit"], 0)

    def test_collision(self):
        src = "\n".join(sample(name, 22) for name in "甲乙丙")
        result = solve(src, 6, 6)
        self.assertFalse(result["plans"])
        self.assertGreater(result["stats"]["time"], 0)

    def test_empty(self):
        with self.assertRaisesRegex(ValueError, "请提供"):
            parse("  \n")

    def test_parallel(self):
        src = sample("甲", 11) + "\n" + sample("甲", 22)
        result = solve(src, 2, 2, blocked=[11])
        self.assertEqual(result["stats"]["feasible"], 1)
        self.assertEqual(result["plans"][0]["rows"][0].slots, (22,))

    def test_dataset(self):
        groups = parse(DATA)
        self.assertEqual((len(groups), sum(map(len, groups))), (13, 18))
        result = solve(DATA)
        self.assertEqual(result["stats"]["feasible"], 192)
        top = result["plans"][0]
        self.assertEqual((top["score"], top["credits"], top["days"]), (53, 16, 5))
        for plan in result["plans"]:
            hours = [t for row in plan["rows"] for t in row.slots]
            self.assertEqual(len(hours), len(set(hours)))
            names = [row.name for row in plan["rows"]]
            self.assertEqual(len(names), len(set(names)))
            self.assertTrue(all(g[0].name in names for g in groups if g[0].required))


if __name__ == "__main__":
    unittest.main()
