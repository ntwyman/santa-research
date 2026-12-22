"""Brute-force tests for check_dual.py on tiny instances (run on host: python3 -I tools/lpcert/test_check_dual.py).
For random small instances (sizes incl. 0 and W, ties) and random certificates (pi of any sign,
sigma >= 0, random D) we compute by exhaustive enumeration:
  * every feasible group and min_{g: max g = m} rc_g  -> V_bf = sum pi + sum sigma r + sum min(0, rc*_m)
  * the exact optimum OPT by subset DP over partitions
and assert the checker's value equals V_bf exactly and ceil(V_bf / D) <= OPT.
Also builds near-tight certificates (pi_m = D*cost-ish) to exercise the bound close to OPT."""
import hashlib, itertools, json, os, random, subprocess, sys, tempfile
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))

def opt(c, W, L):
    n = len(c); full = (1 << n) - 1; f = {0: 0}
    groups = []
    for mask in range(1, full + 1):
        if sum(c[i] for i in range(n) if mask >> i & 1) <= W:
            groups.append((mask, L + 1 + max(i for i in range(n) if mask >> i & 1)))
    bym = {}
    for g, cost in groups:
        low = (g & -g); bym.setdefault(low, []).append((g, cost))
    memo = {0: 0}
    def F(mask):
        if mask in memo: return memo[mask]
        low = mask & -mask; best = None
        for g, cost in bym[low]:
            if g & mask == g:
                v = cost + F(mask & ~g)
                if best is None or v < best: best = v
        memo[mask] = best; return best
    sys.setrecursionlimit(10000)
    return F(full), groups

def run_case(rng, tmp):
    n = rng.randint(1, 9); W = rng.choice([5, 7, 10, 12]); L = rng.randint(0, 3)
    c = [rng.choice([0, 1, 2, W // 2, W - 1, W, rng.randint(0, W)]) for _ in range(n)]
    data = {'input': {'capacities': c}, 'parameters': {'max_group_capacity': W, 'fixed_preparation_time_minutes': L}}
    raw = json.dumps(data).encode(); sha = hashlib.sha256(raw).hexdigest()
    O, groups = opt(c, W, L)
    D = rng.choice([1, 2, 3, 7, 1000])
    mode = rng.random()
    if mode < 0.4:
        pi = [rng.randint(-3 * D, 6 * D) for _ in range(n)]
    else:  # near-tight: share each group's cost roughly by size
        pi = [rng.randint(0, D * (L + 2 + i)) for i in range(n)]
    sigma = [rng.randint(0, 2 * D) if rng.random() < 0.5 else 0 for _ in range(n)]
    S = [sum(c[t:]) for t in range(n)]; r = [max(1, -(-S[t] // W)) for t in range(n)]
    nu = list(itertools.accumulate(sigma))
    rcstar = [None] * n
    for g, cost in groups:
        m = max(i for i in range(n) if g >> i & 1)
        rc = D * cost - nu[m] - sum(pi[i] for i in range(n) if g >> i & 1)
        if rcstar[m] is None or rc < rcstar[m]: rcstar[m] = rc
    V = sum(pi) + sum(s * x for s, x in zip(sigma, r)) + sum(min(0, x) for x in rcstar)
    dp, cp = os.path.join(tmp, 'd.json'), os.path.join(tmp, 'c.json')
    open(dp, 'wb').write(raw)
    json.dump({'data_sha256': sha, 'n': n, 'W': W, 'L': L, 'D': D, 'pi': pi, 'sigma': sigma}, open(cp, 'w'))
    out = json.loads(subprocess.run([sys.executable, '-I', os.path.join(HERE, 'check_dual.py'), dp, cp],
                                    capture_output=True, text=True).stdout)
    assert out['value'] == f'{V}/{D}', (c, W, L, pi, sigma, out, V)
    assert out['dual_feasible'] == all(x >= 0 for x in rcstar)
    assert out['lb'] <= O, (c, W, L, out, O)
    return Fraction(V, D) / O if O else 1, out['dual_feasible']

if __name__ == '__main__':
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 12345)
    best = 0; nfeas = 0
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(300):
            ratio, feas = run_case(rng, tmp); best = max(best, ratio); nfeas += feas
    print(f'300 cases OK; dual-feasible cases {nfeas}; max V/OPT {float(best):.4f}')
