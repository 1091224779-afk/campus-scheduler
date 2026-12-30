from test_engine import SRC, baseline
from engine import solve
import json
from dataclasses import asdict

if __name__ == '__main__':
    for blocked in ([],[33],[11,41],[22,32],[54]):
        for penalty in (0,2,6):
            r = solve(SRC,blocked=blocked,penalty=penalty)
            rank = [(-p['score'],p['days'],-p['credits']) for p in r['plans']]
            check = baseline(blocked,penalty)
            if rank != check[:3] or len(check) != r['stats']['feasible']:
                raise AssertionError((blocked,penalty))
            print(blocked,penalty,len(check),rank[:1],'PASS')
    print(json.dumps(solve(SRC),ensure_ascii=False,default=asdict,indent=2))
