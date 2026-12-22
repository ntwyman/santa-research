"""Exact tests for exact_window conditional mode (absent items = 0, weight ULAST=L+1+a at index a).
Brute force over set partitions of the present items with original-index costs 4+max.
Usage (container, repo root): python3 research/A1b/code/test_conditional.py /tmp/ew"""
import random, subprocess, sys
B = sys.argv[1]; rng = random.Random(11); L = 3
def brute(items):  # items: list of (index, size); min sum(L+1+max) over partitions
    best = [10**9]
    def rec(k, groups):
        if k == len(items):
            best[0] = min(best[0], sum(L + 1 + max(i for i, _ in g) for g in groups)); return
        i, s = items[k]
        for g in groups:
            if sum(x for _, x in g) + s <= 100:
                g.append((i, s)); rec(k + 1, groups); g.pop()
        groups.append([(i, s)]); rec(k + 1, groups); groups.pop()
    rec(0, []); return best[0]
bad = ok = 0
alph = (2, 2, 5, 10, 20, 35, 40, 45, 55, 60, 95)
for trial in range(400):
    n = rng.randint(3, 13)
    c = [rng.choice(alph) if rng.random() < 0.6 else 0 for _ in range(n)]
    present = [i for i in range(n) if c[i]]
    if not present or len(present) > 8: continue
    a = present[0]
    S = 0; V = {}
    for t in range(n - 1, -1, -1): S += c[t]; V[t] = -(-S // 100)
    base = (L + a) * V[a] + sum(V[t] for t in range(a, n))
    want = brute([(i, c[i]) for i in present]) - base
    p = subprocess.run([B, str(a), str(10**6), '11', str(L + 1 + a)], input=f"{n} {' '.join(map(str, c))}",
                       capture_output=True, text=True)
    f = p.stdout.split()
    if p.returncode or int(f[1]) != want or f[3] != '0' or f[4] != '0':
        bad += 1; print('FAIL', c, a, p.stdout, p.returncode, want)
    else: ok += 1
print(f'conditional ok={ok} bad={bad}'); sys.exit(1 if bad else 0)
