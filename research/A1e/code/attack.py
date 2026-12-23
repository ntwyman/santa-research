"""Adversarial harness for the A2e two-ceiling (SPLIT) relaxation.
Property tested: reported r (= min(J_0+1, stored final price)) satisfies r <= OPT - F(U) for ANY leader
profile U with B_t >= V_t, feasible or not, optimal or not. Usage (container, repo root):
  python3 research/A1e/code/attack.py BIN SEED NCASES A LIMITS OFFSETS [maxn]
"""
import os, random, subprocess, sys, json
sys.path.insert(0, 'tools/oracle')
from exact import solve

def V(s):
    S = 0; v = [0]*len(s)
    for i in range(len(s)-1, -1, -1): S += s[i]; v[i] = -(-S//100)
    return v

def ok_profile(s, lead):
    v = V(s); B = 0
    for i in range(len(s)-1, -1, -1):
        B += lead[i]
        if B < v[i]: return False
    return True

def leaders_of(groups, n):
    L = [0]*n
    for g in groups: L[max(g)] = 1
    return L

def feasible(s, groups):
    return all(sum(s[i] for i in g) <= 100 for g in groups) and sorted(i for g in groups for i in g) == list(range(len(s)))

def incumbents(s, opt_groups, rng):
    n = len(s); out = []
    G = [list(g) for g in opt_groups]
    out.append(('opt', leaders_of(G, n)))
    # one extra group: split off the max item of a multi-item group
    for g in G:
        if len(g) >= 2:
            H = [list(x) for x in G if x is not g]; m = max(g)
            H += [[m], [i for i in g if i != m]]
            out.append(('extra', leaders_of(H, n))); break
    # worse leader: move an item x into a group whose max is below x
    cand = []
    for a in range(len(G)):
        for b in range(len(G)):
            if a == b: continue
            for x in G[a]:
                if x > max(G[b]) and sum(s[i] for i in G[b]) + s[x] <= 100 and len(G[a]) > 1:
                    cand.append((a, b, x))
    if cand:
        a, b, x = rng.choice(cand)
        H = [list(g) for g in G]; H[a].remove(x); H[b].append(x)
        out.append(('worseleader', leaders_of(H, n)))
    # split twos: move a 2 into its own group / another group
    twos = [(gi, i) for gi, g in enumerate(G) for i in g if s[i] == 2 and len(g) > 1]
    if twos:
        gi, i = rng.choice(twos); H = [list(g) for g in G]; H[gi].remove(i); H.append([i])
        out.append(('splittwo', leaders_of(H, n)))
    # random greedy feasible
    for p in (0.5, 0.85):
        rooms, L = [], [0]*n
        for i in reversed(range(n)):
            fit = [j for j, r in enumerate(rooms) if r >= s[i]]
            if fit and rng.random() < p: rooms[rng.choice(fit)] -= s[i]
            else: rooms.append(100 - s[i]); L[i] = 1
        out.append((f'greedy{p}', L))
    out.append(('singletons', [1]*n))
    # infeasible-but-valid profiles (only b_i >= 0 is required by the method)
    v = V(s); rise = [int(v[i] > (v[i+1] if i+1 < n else 0)) for i in range(n)]
    out.append(('riseset', rise))
    for _ in range(2):
        L = [max(r, int(rng.random() < 0.3)) for r in rise]
        out.append(('riseplus', L))
    # random leader set satisfying B>=V
    for _ in range(3):
        L = [int(rng.random() < 0.5) for _ in range(n)]
        if ok_profile(s, L): out.append(('randomlead', L))
    return [(k, L) for k, L in out if ok_profile(s, L)]

def main():
    bin_, seed, ncases, A = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    limits = [int(x) for x in sys.argv[5].split(',')]
    offsets = [int(x) for x in sys.argv[6].split(',')]
    maxn = int(sys.argv[7]) if len(sys.argv) > 7 else 12
    rng = random.Random(seed)
    alph = [2]*6 + [5, 10, 15, 25, 35, 40, 45, 50, 55, 60, 65, 80, 90, 95, 100]
    stats = dict(cases=0, viol=0, tight=0, seedorigin=0, fallback=0, cuts=0, merges=0, seedsC=0, seedsP=0, suboptU=0, suboptTight=0)
    viols = []
    for off in offsets:
        cases = []
        for _ in range(ncases):
            s = rng.choices(alph, k=rng.randint(5, maxn))
            opt, groups = solve(s, 100, 3 + off)
            for kind, L in incumbents(s, groups, rng):
                FU = sum(i + off + 4 for i, x in enumerate(L) if x)
                cases.append((s, L, kind, opt - FU))
        raw = str(len(cases)) + '\n' + ''.join(f"{len(s)} {A}\n{' '.join(map(str,s))}\n{' '.join(map(str,L))}\n" for s, L, _, _ in cases)
        for lim in limits:
            out = subprocess.run([bin_], input=raw, capture_output=True, text=True,
                                 env=dict(os.environ, LIMIT=str(lim), OFFSET=str(off)), timeout=3000)
            assert out.returncode == 0, out.stderr[-500:]
            lines = out.stdout.splitlines(); assert len(lines) == len(cases)
            for (s, L, kind, exp), line in zip(cases, lines):
                f = line.split(); r, wd, ed = int(f[0]), int(f[1]), int(f[2])
                a = f.index('ATT'); mg, cu, sc, sp, org, sec = map(int, f[a+1:a+7])
                stats['cases'] += 1; stats['cuts'] += cu > 0; stats['merges'] += mg > 0
                stats['seedsC'] += sc > 0; stats['seedsP'] += sp > 0
                stats['seedorigin'] += org >= 0; stats['fallback'] += (r == sec + 1)
                if exp < 0: stats['suboptU'] += 1; stats['suboptTight'] += (r == exp)
                if wd or ed:  # unrepresented transitions: method makes no claim
                    stats.setdefault('omitted', 0); stats['omitted'] += 1; continue
                if r > exp:
                    stats['viol'] += 1
                    viols.append(dict(sizes=s, leaders=L, kind=kind, offset=off, limit=lim, A=A, reported=r, opt_minus_FU=exp, line=line))
                stats['tight'] += r == exp
    print(json.dumps(stats))
    for v in viols[:20]: print('VIOLATION', json.dumps(v))

main()
