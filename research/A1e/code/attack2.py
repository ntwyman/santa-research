"""Larger-instance attack: canonical-data slices [a,a+m) at original offset a, incumbents = UB restricted to the
slice, best-of-R randomized best-fit plans, singletons-heavy plans, rise set. OPT from research/A1b exact_window
(conditional mode with ULAST=4+a == objective sum(4+a+local max)), validated vs tools/oracle earlier.
Usage: attack2.py ENGINE EXACT SEED NSLICES MMIN MMAX A LIMITS"""
import json, os, random, subprocess, sys
eng, exa, seed, ns, mmin, mmax, A = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
limits = [int(x) for x in sys.argv[8].split(',')]
c = json.load(open('data/santas_list_capacities.json'))['input']['capacities']
P = json.load(open('data/ub_a2b.json'))
rng = random.Random(seed)
def V(s):
    S = 0; v = [0]*len(s)
    for i in range(len(s)-1, -1, -1): S += s[i]; v[i] = -(-S//100)
    return v
def okp(s, L):
    v = V(s); B = 0
    for i in range(len(s)-1, -1, -1):
        B += L[i]
        if B < v[i]: return False
    return True
def exact_opt(s, off, Fbest):
    v = V(s); n = len(s)
    base = (3 + off) * v[0] + sum(v)  # vol for offset objective: (L+off)*V_0 + sum V_t with weight (4+off) at 0
    inp = f"{n} " + ' '.join(map(str, s))
    try:
        o = subprocess.run([exa, '0', str(Fbest - base), '11', str(4 + off)], input=inp, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None
    f = o.stdout.split()
    if o.returncode != 0 or len(f) < 5 or f[3] != '0' or f[4] != '0' or f[1] == 'INF': return None
    return base + int(f[1])
def greedy(s, p, bestfit):
    n = len(s); rooms = []; L = [0]*n
    for i in reversed(range(n)):
        fit = [j for j, r in enumerate(rooms) if r >= s[i]]
        if fit and rng.random() < p:
            j = min(fit, key=lambda j: rooms[j]) if bestfit else rng.choice(fit); rooms[j] -= s[i]
        else: rooms.append(100 - s[i]); L[i] = 1
    return L
stats = dict(cases=0, viol=0, tight=0, seedorigin=0, fallback=0, cuts=0, merges=0, seedsC=0, seedsP=0, suboptU=0, suboptTight=0, omitted=0)
viols = []
cases = []
for _ in range(ns):
    m = rng.randint(mmin, mmax); a = rng.randrange(0, len(c) - m)
    s = c[a:a+m]
    lead = [0]*m
    for g in P:
        h = [i for i in g if a <= i < a+m]
        if h: lead[max(h)-a] = 1
    incs = [('ubslice', lead)]
    best = None
    for _ in range(150):
        L = greedy(s, 0.97, True); F = sum(i+a+4 for i, x in enumerate(L) if x)
        if best is None or F < best[0]: best = (F, L)
    incs.append(('bestfit150', best[1]))
    incs.append(('greedy0.7', greedy(s, 0.7, False)))
    Fbest = min(sum(i+a+4 for i, x in enumerate(L) if x) for _, L in incs)
    opt = exact_opt(s, a, Fbest)
    if opt is None:
        stats['oracle_skip'] = stats.get('oracle_skip', 0) + 1; continue
    v = V(s); incs.append(('riseset', [int(v[i] > (v[i+1] if i+1 < m else 0)) for i in range(m)]))
    for k, L in incs:
        if okp(s, L): cases.append((s, a, L, k, opt - sum(i+a+4 for i, x in enumerate(L) if x)))
for lim in limits:
    for (s, a, L, k, exp) in cases:
        raw = f"1\n{len(s)} {A}\n{' '.join(map(str,s))}\n{' '.join(map(str,L))}\n"
        o = subprocess.run([eng], input=raw, capture_output=True, text=True, env=dict(os.environ, LIMIT=str(lim), OFFSET=str(a)), timeout=600)
        if o.returncode != 0:
            stats['crash'] = stats.get('crash', 0) + 1
            if stats['crash'] <= 3: print('CRASH', json.dumps(dict(a=a, m=len(s), kind=k, limit=lim, A=A, rc=o.returncode, err=o.stderr[-400:], sizes=s, leaders=L)))
            continue
        f = o.stdout.split(); r, wd, ed = int(f[0]), int(f[1]), int(f[2])
        i = f.index('ATT'); mg, cu, sc, sp, org, sec = map(int, f[i+1:i+7])
        stats['cases'] += 1; stats['cuts'] += cu > 0; stats['merges'] += mg > 0; stats['seedsC'] += sc > 0; stats['seedsP'] += sp > 0
        stats['seedorigin'] += org >= 0; stats['fallback'] += r == sec + 1
        if exp < 0: stats['suboptU'] += 1; stats['suboptTight'] += r == exp
        if wd or ed: stats['omitted'] += 1; continue
        if r > exp: stats['viol'] += 1; viols.append(dict(a=a, m=len(s), kind=k, limit=lim, A=A, reported=r, exp=exp, sizes=s, leaders=L))
        stats['tight'] += r == exp
print(json.dumps(stats))
for v in viols[:10]: print('VIOLATION', json.dumps(v))
