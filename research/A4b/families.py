"""A4b hard families. gen(name, n, seed) -> (sizes, W, L). Sizes are 2 or multiples of 5 <= W.
Families (see research/A4b/README.md for the rationale):
  heavy30/heavy60 : 30% / 60% items in 55..95, rest from the canonical histogram (2..45)
  runs20/runs200  : canonical histogram, blocks of identical sizes of mean length 20 / 200
  twos60          : 60% twos, rest canonical non-two sizes
  half            : sizes 45/50/55 uniformly, 10% twos
  asc/desc        : canonical histogram sorted ascending / descending by index
  saw40           : alternating blocks of 40 x 55 and 40 x 45 (high incumbent excess peaks)
  smallW30/W50    : W=30 (sizes 2..30) / W=50 (canonical sizes, all <= 45)
  L0/L1000        : canonical i.i.d. law with L=0 / L=1000
  W120            : canonical i.i.d. law at W=120"""
import json, random
from collections import Counter

_H = None
def hist():
    global _H
    if _H is None:
        c = Counter(json.load(open('data/santas_list_capacities.json'))['input']['capacities'])
        _H = (sorted(c), [c[x] for x in sorted(c)])
    return _H

def canon(rng, k, exclude=()):
    xs, ws = hist()
    pairs = [(x, w) for x, w in zip(xs, ws) if x not in exclude]
    return rng.choices([p[0] for p in pairs], [p[1] for p in pairs], k=k)

FAMILIES = ['heavy30', 'heavy60', 'runs20', 'runs200', 'twos60', 'half', 'asc', 'desc', 'saw40',
            'smallW30', 'W50', 'L0', 'L1000', 'W120']

def gen(name, n, seed):
    rng = random.Random(f'{name}-{n}-{seed}')
    W, L = 100, 3
    if name.startswith('heavy'):
        p = int(name[5:]) / 100
        s = [5 * rng.randint(11, 19) if rng.random() < p else canon(rng, 1)[0] for _ in range(n)]
    elif name.startswith('runs'):
        m = int(name[4:]); s = []
        while len(s) < n:
            s += canon(rng, 1) * max(1, int(rng.expovariate(1 / m)))
        s = s[:n]
    elif name == 'twos60':
        s = [2 if rng.random() < 0.6 else canon(rng, 1, exclude=(2,))[0] for _ in range(n)]
    elif name == 'half':
        s = [2 if rng.random() < 0.1 else rng.choice([45, 50, 55]) for _ in range(n)]
    elif name in ('asc', 'desc'):
        s = sorted(canon(rng, n), reverse=(name == 'desc'))
    elif name == 'saw40':
        s = [(55 if (i // 40) % 2 == 0 else 45) for i in range(n)]
    elif name == 'smallW30':
        W = 30; s = [rng.choice([2, 2, 5, 10, 15, 20, 25, 30]) for _ in range(n)]
    elif name == 'W50':
        W = 50; s = canon(rng, n)
    elif name in ('L0', 'L1000'):
        L = int(name[1:]); s = canon(rng, n)
    elif name == 'W120':
        W = 120; s = canon(rng, n)
    else:
        raise ValueError(name)
    assert len(s) == n and all(x == 2 or (x % 5 == 0 and 0 < x <= W) for x in s)
    return s, W, L

if __name__ == '__main__':
    import sys
    name, n, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    s, W, L = gen(name, n, seed)
    open(out, 'w').write(f"{n}\n{' '.join(map(str, s))}\n")
    print(W, L)
