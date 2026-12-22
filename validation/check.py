"""Independent trusted checker for the ordered capacitated partition problem.

Written from start_here.md section 2 only; shares no code with santai/santa.
Usage: python3 -I validation/check.py DATA.json PLAN.json   (full instance only; no prefix/offset modes)
Prints JSON: cost, groups, suffix-volume LB. Exit 1 on any violation.
"""
import hashlib, json, sys

def load_sizes(path):
    d = json.loads(open(path, 'rb').read())
    c = d['input']['capacities'] if isinstance(d, dict) else d
    W = d['parameters']['max_group_capacity'] if isinstance(d, dict) else 100
    L = d['parameters']['fixed_preparation_time_minutes'] if isinstance(d, dict) else 3
    assert all(type(x) is int and x >= 0 for x in c)
    return c, W, L

def check(c, W, L, plan):
    n = len(c)
    if type(plan) is not list: raise ValueError('plan must be a list of groups')
    seen = bytearray(n); cost = 0
    for g in plan:
        if type(g) is not list or not g: raise ValueError('empty or non-list group')
        load = 0
        for i in g:
            if type(i) is not int: raise ValueError(f'non-integer index {i!r}')
            if not 0 <= i < n: raise ValueError(f'index out of range {i}')
            if seen[i]: raise ValueError(f'duplicate index {i}')
            seen[i] = 1; load += c[i]
        if load > W: raise ValueError(f'group over capacity {load}')
        cost += L + 1 + max(g)
    if not all(seen): raise ValueError(f'missing index {seen.index(0)}')
    return cost

def volume_lb(c, W, L):
    S = 0; total = 0
    for x in reversed(c):
        S += x; total += max(-(-S // W), 1)
    return L * max(-(-S // W), 1 if c else 0) + total

if __name__ == '__main__':
    c, W, L = load_sizes(sys.argv[1])
    raw = open(sys.argv[2], 'rb').read()
    cost = check(c, W, L, json.loads(raw))
    print(json.dumps({'plan_sha256': hashlib.sha256(raw).hexdigest(),
                      'data_sha256': hashlib.sha256(open(sys.argv[1], 'rb').read()).hexdigest(),
                      'n': len(c), 'W': W, 'L': L, 'groups': len(json.loads(raw)), 'cost': cost,
                      'volume_lb': volume_lb(c, W, L), 'total_size': sum(c)}))
