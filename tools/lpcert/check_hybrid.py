"""Checker for hybrid (H5) certificates: LP-pricing term + weighted reservation-DP term.

Extends check_dual.py (same exact-integer pricing, copied, no shared code with tools/lp). Claim checked:
for pi (any sign), sigma >= 0 (integers over common denominator D), nu_m = sum_{t<=m} sigma_t,
    F(P) = sum_g rc_g + sum_i pi_i + sum_t sigma_t B_t(P)      for every feasible partition P,
so  F(P) >= ceil( [ sum pi + sum_m min(0, rc*_m) + DP_sigma ] / D ),
where DP_sigma is any valid lower bound on min_P sum_t sigma_t B_t(P) (in the same 1/D units).
Here DP_sigma is produced by running the weighted R7 engine (tools/hybrid/wlevels.cpp) on the prefix
with weights sigma; its validity for general sigma >= 0 is the open proof obligation
(research/A3b/proof-obligations.md). This checker therefore verifies everything EXCEPT that obligation,
and records the engine binary hash. It also reports the LP+V value (DP_sigma replaced by sum sigma r)
as a cross-check (it must equal check_dual's value) and the DP gain DP_sigma - sum sigma r (>= 0).

Usage: python3 -I tools/lpcert/check_hybrid.py DATA.json CERT.json ENGINE K H C [--strict]
"""
import hashlib, json, subprocess, sys


def fail(msg):
    print(json.dumps({'ok': False, 'error': msg})); sys.exit(1)


def main(argv):
    if len(argv) < 7: fail('usage: check_hybrid.py DATA CERT ENGINE K H C [--strict]')
    strict = '--strict' in argv[7:]
    raw = open(argv[1], 'rb').read(); data = json.loads(raw)
    sizes = data['input']['capacities']; W = data['parameters']['max_group_capacity']
    L = data['parameters']['fixed_preparation_time_minutes']
    certraw = open(argv[2], 'rb').read(); cert = json.loads(certraw)
    if cert.get('data_sha256') != hashlib.sha256(raw).hexdigest(): fail('data hash mismatch')
    n, D = cert['n'], cert['D']
    if any(type(v) is not int for v in (n, D, W, L, cert['W'], cert['L'])): fail('non-integer header')
    if cert['W'] != W or cert['L'] != L or D <= 0 or not 1 <= n <= len(sizes): fail('bad header')
    if W != 100: fail('engine assumes W = 100')
    c = sizes[:n]
    if any(type(x) is not int or x <= 0 or x > W or (x != 2 and x % 5) for x in c): fail('size outside engine alphabet')
    pi, sigma = cert['pi'], cert['sigma']
    if type(pi) is not list or type(sigma) is not list or len(pi) != n or len(sigma) != n: fail('bad pi/sigma')
    if any(type(v) is not int for v in pi + sigma): fail('non-integer entry')
    if any(v < 0 for v in sigma) or sum(sigma) > 2 ** 58: fail('need sigma >= 0 and sum(sigma) <= 2^58 (engine headroom)')

    r = [0] * n; S = 0
    for t in range(n - 1, -1, -1):
        S += c[t]; r[t] = max(1, (S + W - 1) // W)
    best = [0] * (W + 1); nu = 0; neg = 0; nviol = 0; minrc = None
    for m in range(n):
        nu += sigma[m]
        rc = D * (L + 1 + m) - nu - pi[m] - best[W - c[m]]
        minrc = rc if minrc is None else min(minrc, rc)
        if rc < 0: neg += rc; nviol += 1
        p = pi[m]; cm = c[m]
        if p > 0:
            for w in range(W, cm - 1, -1):
                v = best[w - cm] + p
                if v > best[w]: best[w] = v

    eng = [argv[3], argv[4], argv[5], argv[6]]
    payload = ' '.join(map(str, [n, *c, *sigma])) + '\n'
    out = subprocess.run(eng, input=payload.encode(), capture_output=True, timeout=280)
    if out.returncode or not out.stdout.strip().lstrip(b'-').isdigit(): fail(f'engine failed: {out.returncode} {out.stdout[:80]!r}')
    dp = int(out.stdout)
    sr = sum(s * x for s, x in zip(sigma, r))
    if dp < sr: fail(f'engine value {dp} below its own volume term {sr}: engine inconsistent')
    V = sum(pi) + neg + dp; Vlp = sum(pi) + neg + sr
    feasible = nviol == 0
    res = {'ok': feasible or not strict, 'n': n, 'D': D, 'K_H_C': argv[4:7],
           'engine_sha256': hashlib.sha256(open(argv[3], 'rb').read()).hexdigest(),
           'cert_sha256': hashlib.sha256(certraw).hexdigest(), 'dual_feasible': feasible, 'violated_m': nviol,
           'min_reduced_cost': f'{minrc}/{D}', 'dp_sigma': f'{dp}/{D}', 'sum_sigma_r': f'{sr}/{D}',
           'dp_gain': f'{dp - sr}/{D}', 'dp_gain_float': (dp - sr) / D,
           'lpv_value': f'{Vlp}/{D}', 'lpv_lb': -((-Vlp) // D),
           'hybrid_value': f'{V}/{D}', 'hybrid_lb': -((-V) // D), 'hybrid_float': V / D}
    print(json.dumps(res)); sys.exit(0 if res['ok'] else 1)


if __name__ == '__main__':
    main(sys.argv)
