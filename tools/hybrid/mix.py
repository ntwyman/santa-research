"""Certificates on the segment between the R7 point (pi=0, sigma=(L+1,1,...,1)) and an LP+V certificate.
theta = p/q:  pi' = p*pi,  sigma' = (q-p)*D*sigma_R7 + p*sigma,  D' = q*D  (exact integers).
rc'(g) = (1-theta)*[cost_g - nu_R7(max g)] + theta*rc_LP(g) = theta*rc_LP(g), since cost_g = nu_R7(max g):
an exactly dual-feasible LP certificate stays exactly dual feasible.
Usage: python3 tools/hybrid/mix.py CERT.json OUTPREFIX q p1 p2 ...
"""
import json, sys
cert = json.load(open(sys.argv[1])); out = sys.argv[2]; q = int(sys.argv[3])
n, D, L = cert['n'], cert['D'], cert['L']; sR7 = [L + 1] + [1] * (n - 1)
for p in map(int, sys.argv[4:]):
    c = dict(cert, D=q * D, pi=[p * x for x in cert['pi']],
             sigma=[(q - p) * D * a + p * b for a, b in zip(sR7, cert['sigma'])])
    json.dump(c, open(f'{out}.t{p}of{q}.cert.json', 'w'))
