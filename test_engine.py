import itertools
import unittest
from collections import Counter
from pathlib import Path
from engine import solve, parse

SRC = Path(__file__).with_name("example.txt").read_text(encoding="utf8")
LINE = SRC.splitlines()[0]


def baseline(blocked, penalty):
    # 直接展开全部组合，不调用搜索实现或剪枝逻辑
    options = [g if g[0].required else g+[None] for g in parse(SRC)]
    answers = []
    for selection in itertools.product(*options):
        rows = [c for c in selection if c]
        hours = [t for c in rows for t in c.slots]
        days = Counter(t//10 for t in hours)
        credits = sum(c.credits for c in rows)
        if len(hours) != len(set(hours)) or set(hours).intersection(blocked):
            continue
        if max(days.values()) <= 3 and 14 <= credits <= 16:
            score = sum(c.weight for c in rows)-penalty*sum(t%10 == 1 for t in hours)
            answers.append((-score,len(days),-credits))
    return sorted(answers)


class ScheduleTests(unittest.TestCase):
    def test_oracle(self):
        for blocked in ([],[33],[11,41],[22,32],[54]):
            for penalty in (0,2,6):
                with self.subTest(blocked=blocked, penalty=penalty):
                    expected = baseline(blocked,penalty)
                    actual = solve(SRC,blocked=blocked,penalty=penalty)
                    self.assertEqual(len(expected),actual['stats']['feasible'])
                    self.assertEqual(expected[:3],[(-p['score'],p['days'],-p['credits'])
                                                   for p in actual['plans']])

    def test_conflict(self):
        r = solve(SRC,blocked=[33])
        self.assertFalse(r['plans'])
        self.assertTrue(any("开源软件基础" in s for s in r['notes']))

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,"第2行"):
            parse(LINE+'\n'+LINE)

    def test_expression(self):
        with self.assertRaises(ValueError):
            parse(LINE.replace('4,9','2+2,9'))

    def test_credit_range(self):
        with self.assertRaises(ValueError):
            solve(SRC,18,14)

    def test_exact(self):
        self.assertEqual(solve(LINE,4,4)['plans'][0]['score'],7)

    def test_capacity(self):
        self.assertFalse(solve(SRC,daily=1)['plans'])

    def test_consistency(self):
        with self.assertRaises(ValueError):
            parse(LINE+'\n'+LINE.replace('4,9','3,9'))

    def test_invalid_slot(self):
        with self.assertRaises(ValueError):
            parse(LINE.replace('11,32','11,36'))

    def test_repeat_time(self):
        with self.assertRaises(ValueError):
            parse(LINE.replace('11,32','11,11'))

    def test_limit(self):
        with self.assertRaises(ValueError):
            parse('\n'.join(LINE.replace('数据结构',str(i)).replace('True','False') for i in range(19)))


if __name__ == '__main__':
    unittest.main()

