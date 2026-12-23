"""Small-n oracle validation of cert.cpp on the A4b hard families.
Usage (repo root, container): python3 research/A4b/fam_oracle.py CERT BEAM NPER
For every family: NPER instances with n in 6..12 from families.gen; incumbents =
my beam plan, the oracle optimum and all singletons; cert with the certificate's
parameters (E=30). Fails on any value above OPT - F(U); counts closures."""
import json, os, subprocess, sys, collections, random
sys.path[:0] = ['research/A4b', 'tools/oracle']
from families import gen, FAMILIES
from exact import solve, score
CERT, BEAM, NPER = sys.argv[1], sys.argv[2], int(sys.argv[3])
st = collections.Counter()
for fam in FAMILIES:
    for seed in range(NPER):
        n = random.Random(seed).randint(6, 12)
        s, W, L = gen(fam, n, 1000 + seed)
        opt, og = solve(s, W, L)
        inp = f"{n}\n{' '.join(map(str, s))}\n"
        b = subprocess.run([BEAM, '--W', str(W), '--L', str(L), '--K', '64', '--E', '30'], input=inp,
                           capture_output=True, text=True, check=True)
        bg = json.loads(b.stdout)
        for name, U in (('beam', bg), ('opt', og), ('single', [[i] for i in range(n)])):
            FU = score(s, U, W, L)
            ci = inp + f"{len(U)}\n{' '.join(str(max(g)) for g in U)}\n"
            p = subprocess.run([CERT, '--W', str(W), '--L', str(L), '--E', '30'], input=ci, capture_output=True, text=True)
            assert p.returncode == 0, (fam, s, U, p.stderr)
            f = dict(kv.split('=', 1) for kv in p.stdout.split()[1:])
            d, drop = int(f['min_delta']), int(f['dropped_E']) + int(f['dropped_big'])
            if drop: st[f'{fam}:dropped'] += 1; continue
            if d > opt - FU:
                raise SystemExit(f'OVERESTIMATE {fam} {name} d={d} gap={opt-FU} s={s} W={W} L={L} U={U}')
            st[f'{fam}:{name}:{"closed" if FU + d == opt else "open"}'] += 1
            if name == 'beam': st[f'{fam}:beam_optimal'] += FU == opt
print('PASS', json.dumps(dict(sorted(st.items()))))
