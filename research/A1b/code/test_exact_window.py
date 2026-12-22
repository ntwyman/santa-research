"""Exact-oracle tests for exact_window (F10 discipline). Run inside the container from the repo root:
   python3 research/A1b/code/test_exact_window.py /tmp/ew
Checks, on the tools/oracle suite (canonical-alphabet cases only):
  (1) a=0:  vol + E(0) == OPT (exact.solve, L=3) whenever merges=drops=0, and <= OPT always;
  (2) a>0:  E(a) == solve(c[a:], L=0) - sum_{t>=a} V_t  (suffix-partial objective, original indices);
  (3) pruning: with U = exact value the answer is unchanged; with U = exact-1 it reports INF."""
import subprocess, sys, random
sys.path.insert(0, 'tools/oracle')
import cases, exact
B = sys.argv[1]
def run(sizes, a, U, emax=11):
    out = subprocess.run([B, str(a), str(U), str(emax)], input=f"{len(sizes)} {' '.join(map(str, sizes))}",
                         capture_output=True, text=True, timeout=60)
    if out.returncode: return None
    f = out.stdout.split(); return (None if f[1] == 'INF' else int(f[1])), int(f[3]), int(f[4])
def V(sizes):
    S = 0; v = []
    for x in reversed(sizes): S += x; v.append(-(-S // 100))
    return v[::-1]
ok = bad = skipped = inexact = 0
rng = random.Random(7)
for fam, sizes, _ in cases.suite():
    if any(x <= 0 or (x != 2 and x % 5) or x > 100 for x in sizes) or len(sizes) > 13: skipped += 1; continue
    v = V(sizes); vol = 3 * v[0] + sum(v)
    opt = exact.solve(list(sizes), 100, 3)[0]
    for a in sorted({0, rng.randrange(len(sizes)), len(sizes) // 2}):
        target = opt - vol if a == 0 else exact.solve(list(sizes[a:]), 100, 0)[0] - sum(v[a:])
        r = run(sizes, a, 10**6)
        if r is None: bad += 1; print('ERR', fam, sizes, a); continue
        E, mg, dr = r
        if mg or dr:
            inexact += 1
            if E > target: bad += 1; print('OVER', fam, sizes, a, E, target)
            continue
        if E != target: bad += 1; print('MISMATCH', fam, sizes, a, E, target); continue
        r1 = run(sizes, a, target); r2 = run(sizes, a, target - 1)
        if r1[0] != target or r2[0] is not None: bad += 1; print('PRUNE', fam, sizes, a, r1, r2, target); continue
        ok += 1
print(f'ok={ok} bad={bad} inexact(merge/drop, checked <=)={inexact} skipped_cases={skipped}')
sys.exit(1 if bad else 0)
