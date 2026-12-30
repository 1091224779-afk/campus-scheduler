"""课程按名称分组，每个班级占用一组周课时。"""
import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class qwerty:
    name: str
    teacher: str
    room: str
    credits: int
    weight: int
    required: bool
    slots: tuple


def parse(source):
    """只读取 course 的字面量参数，不执行用户代码。"""
    groups = {}
    if len(source) > 6000:
        raise ValueError("课程文本过长")
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        raise ValueError(f"第{e.lineno}行语法错误") from e
    for stmt in tree.body:
        call = getattr(stmt, 'value', None)
        def check(condition, msg):
            if not condition:
                raise ValueError(f"第{stmt.lineno}行 · {msg}")
        check(isinstance(stmt, ast.Expr) and isinstance(call, ast.Call)
              and isinstance(call.func, ast.Name) and call.func.id == 'course'
              and not call.keywords and len(call.args) == 7
              and all(isinstance(x, ast.Constant) for x in call.args),
              "只能使用含七个常量参数的 course 声明")
        name, teacher, room, credit, weight, req, times = [x.value for x in call.args]
        check(all(type(s) is str and s.strip() == s and 0 < len(s) <= 20
                  and s.isprintable() for s in (name, teacher, room)), "名称、教师或教室不合法")
        check(type(credit) is int and 1 <= credit <= 10 and type(weight) is int
              and 0 <= weight <= 10 and type(req) is bool, "学分1到10，偏好0到10，必修用True或False")
        check(type(times) is str and times and all(len(t) == 2 and all(c in '12345' for c in t)
              for t in times.split(',')), "时段应形如 11,32")
        slots = tuple(sorted(map(int, times.split(','))))
        check(len(slots) == len(set(slots)), "同一班次时段重复")
        group = groups.setdefault(name, [])
        check(not group or (group[0].credits, group[0].required) == (credit, req),
              "同名课程的学分或必修属性不一致")
        row = qwerty(name, teacher, room, credit, weight, req, slots)
        check(row not in group, "重复班次")
        group.append(row)
    size = 1
    for group in groups.values():
        size *= len(group) + int(not group[0].required)
    if not groups or len(groups) > 24 or size > 300000:
        raise ValueError("请提供1至24门课程，候选组合不超过30万")
    return sorted(groups.values(), key=lambda g: not g[0].required)


def solve(source, low=14, high=16, daily=3, blocked=(), penalty=2):
    groups = parse(source)
    if not (0 <= low <= high <= 240 and 1 <= daily <= 5 and 0 <= penalty <= 10):
        raise ValueError("检查学分区间、每日课次和早课扣分")
    forbidden = set(blocked)
    remaining = [0]
    for g in reversed(groups):
        remaining.append(remaining[-1] + g[0].credits)
    best, stats = [], dict(nodes=0, feasible=0, time=0, load=0, credit=0)
    reasons = {}
    def visit(i, chosen, occupied, credits, score):
        stats['nodes'] += 1
        if credits > high or credits + remaining[len(groups)-i] < low:
            stats['credit'] += 1
            return
        if i == len(groups):
            stats['feasible'] += 1
            days = len({t//10 for t in occupied})
            best.append(dict(score=score, credits=credits, days=days, rows=chosen))
            best.sort(key=lambda r: (-r['score'], r['days'], -r['credits']))
            del best[3:]
            return
        group = groups[i]
        for c in group:
            clash = set(c.slots) & (forbidden | occupied)
            if clash:
                stats['time'] += 1
                t = min(clash)
                other = '禁排时间' if t in forbidden else next(x.name for x in chosen if t in x.slots)
                reasons[f"{c.name}与{other}在周{'一二三四五'[t//10-1]}第{t%10}大节冲突"] = 1
                continue
            new = occupied.union(c.slots)
            if any(sum(x//10 == d for x in new) > daily for d in {t//10 for t in c.slots}):
                stats['load'] += 1
                continue
            visit(i+1, chosen+[c], new, credits+c.credits,
                  score+c.weight-penalty*sum(t%10 == 1 for t in c.slots))
        if not group[0].required:
            visit(i+1, chosen, occupied, credits, score)
    visit(0, [], set(), 0, 0)
    notes = list(reasons)[:4]
    if stats['credit']:
        notes.append("部分分支超过学分上限或剩余学分不足，请核对学分区间")
    if stats['load']:
        notes.append("部分分支超过每日课次上限")
    return dict(plans=best, stats=stats, notes=notes, count=len(groups))

