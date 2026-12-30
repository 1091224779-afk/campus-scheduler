"""补充实验：按学分区间和每日课次上限分组，用独立穷举核对。"""
from collections import Counter
from itertools import product
import csv
from pathlib import Path
from engine import parse, solve
from test_engine import SRC


def verify():
    groups = parse(SRC)
    choices = [g if g[0].required else [*g, None] for g in groups]
    ranks = []
    total = 0
    for items in product(*choices):
        total += 1
        rows = [x for x in items if x]
        slots = [t for x in rows for t in x.slots]
        if len(slots) != len(set(slots)):
            continue
        days = Counter(t // 10 for t in slots)
        score = sum(x.weight for x in rows) - 2 * sum(t % 10 == 1 for t in slots)
        ranks.append((max(days.values()), sum(x.credits for x in rows), score, len(days)))
    print('combinations:', total, 'without overlap:', len(ranks))
    yield ['最低学分','最高学分','每日上限','可行数','最高分','最优天数','最优学分','节点数','核对']
    for low, high in [(11,11),(14,16),(16,16),(17,19)]:
        for limit in range(1,6):
            r = solve(SRC, low=low, high=high, daily=limit)
            base = sorted((-s,d,-c) for m,c,s,d in ranks if m<=limit and low<=c<=high)
            actual = [(-x['score'],x['days'],-x['credits']) for x in r['plans']]
            if len(base)!=r['stats']['feasible'] or actual != base[:3]:
                raise AssertionError((low,high,limit))
            top = [-base[0][0],base[0][1],-base[0][2]] if base else ['—']*3
            yield [low,high,limit,len(base),*top,r['stats']['nodes'],'PASS']


if __name__ == '__main__':
    with Path(__file__).with_name('sensitivity.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        for row in verify():
            print(*row)
            writer.writerow(row)
