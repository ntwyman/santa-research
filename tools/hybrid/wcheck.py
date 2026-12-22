"""Weighted oracle suite: weighted R7 engine must never exceed the weighted exact optimum.

For every case of A2's deterministic suite (tools/oracle/cases.py, 600 inputs; inputs outside the
canonical alphabet are skipped since the engine rejects them) and several weight vectors per case:
  unit   sigma = (4,1,...,1)            -> must also equal original-engine output (passed as --orig)
  rand   uniform integers 0..5
  sparse 70% zeros, others 1..4 (shape of sigma_LP)
  big    sparse with values up to 5*2^24 (scale of the D=2^24 certificates)
  spike  a single nonzero weight
Usage (container): python tools/hybrid/wcheck.py ENGINE K H C [--orig ORIG_ENGINE] [--seed S] [--enum]
"""
import argparse, json, os, random, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'oracle'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cases import suite
from wexact import wsolve, wenumerate


def engine(cmd, sizes, sigma=None):
    payload = ' '.join(map(str, (len(sizes), *sizes, *(sigma or ())))) + '\n'
    r = subprocess.run(cmd, input=payload.encode(), capture_output=True, timeout=10)
    if r.returncode: raise SystemExit(f'engine exit {r.returncode} on {sizes} {sigma}')
    return int(r.stdout)


def weights(rng, n):
    yield 'unit', [4] + [1] * (n - 1)
    yield 'rand', [rng.randint(0, 5) for _ in range(n)]
    yield 'sparse', [0 if rng.random() < 0.7 else rng.randint(1, 4) for _ in range(n)]
    yield 'big', [0 if rng.random() < 0.6 else rng.randint(1, 5 << 24) for _ in range(n)]
    s = [0] * n; s[rng.randrange(n)] = rng.randint(1, 9); yield 'spike', s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('engine'); ap.add_argument('K'); ap.add_argument('H'); ap.add_argument('C')
    ap.add_argument('--orig'); ap.add_argument('--seed', type=int, default=5); ap.add_argument('--enum', action='store_true')
    a = ap.parse_args(); rng = random.Random(a.seed)
    cmd = [a.engine, a.K, a.H, a.C]; orig = [a.orig, a.K, a.H, a.C] if a.orig else None
    stats = {}; t0 = time.process_time(); skipped = 0
    for fam, sizes, _ in suite():
        sizes = list(sizes)
        if any(x <= 0 or x > 100 or (x != 2 and x % 5) for x in sizes): skipped += 1; continue
        for kind, sig in weights(rng, len(sizes)):
            opt = wsolve(sizes, sig)
            if a.enum and len(sizes) <= 8: assert wenumerate(sizes, sig) == opt
            b = engine(cmd, sizes, sig)
            if b > opt: raise SystemExit(f'VIOLATION {fam} {sizes} sigma={sig}: bound {b} > opt {opt}')
            if kind == 'unit' and orig:
                bo = engine(orig, sizes); bd = engine(cmd, sizes)
                if not (bo == b == bd): raise SystemExit(f'unit mismatch {sizes}: orig {bo} weighted {b} default {bd}')
            st = stats.setdefault(kind, [0, 0]); st[0] += 1; st[1] += (b == opt)
    print(json.dumps({'K': a.K, 'H': a.H, 'C': a.C, 'skipped_outside_alphabet': skipped,
                      'cases_and_tight_by_weight': stats, 'cpu_s': round(time.process_time() - t0, 1)}))


if __name__ == '__main__':
    main()
