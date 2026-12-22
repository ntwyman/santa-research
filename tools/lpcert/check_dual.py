"""Independent checker for set-partitioning dual (Lagrangian) lower-bound certificates.

Shares no code with tools/lp. Pure Python integers only; no floating point anywhere.

Problem (start_here.md §2): ordered sizes c_0..c_{n-1}, capacity W, fixed cost L; partition the
indices into groups g with sum c <= W; F = sum_g (L + 1 + max g).

Certificate JSON: {"data_sha256", "n", "W", "L", "D", "pi": [n ints], "sigma": [n ints]}
(values are numerators over the common positive integer denominator D). The instance is the
standalone prefix c_0..c_{n-1} of the data file (no offset).

Theorem checked. Let r_t = max(1, ceil(S_t / W)), S_t = sum_{i>=t} c_i. Let sigma_t >= 0 and pi
arbitrary, nu_m = sum_{t<=m} sigma_t, and for every m
    rc*_m = min over feasible g with max g = m of  (L+1+m) - nu_m - sum_{i in g} pi_i
          = (L+1+m) - nu_m - pi_m - K_m(W - c_m),
K_m(w) = max { sum_{i in T} pi_i : T subset of {0..m-1}, sum_{i in T} c_i <= w }  (empty T allowed).
Then every feasible partition P satisfies
    F(P) >= sum_i pi_i + sum_t sigma_t r_t + sum_m min(0, rc*_m)  =: V.
Proof. F(P) = sum_g [rc_g + pi(g) + nu_{max g}]. sum_g pi(g) = sum_i pi_i (partition).
sum_g nu_{max g} = sum_t sigma_t B_t where B_t = #{g : max g >= t}; the groups with max >= t contain
all items >= t (an item i >= t lies in a group whose max >= i >= t), so W*B_t >= S_t, and B_t >= 1
when t < n; hence B_t >= r_t and sigma_t >= 0 gives sum_t sigma_t B_t >= sum_t sigma_t r_t.
Distinct groups have distinct maxima, and rc_g >= rc*_{max g} >= min(0, rc*_{max g}), so
sum_g rc_g >= sum_m min(0, rc*_m).  F is an integer, so F >= ceil(V).
If every rc*_m >= 0 the certificate is exactly dual feasible for the LP with suffix cuts and V is
its dual objective.

Usage: python3 -I tools/lpcert/check_dual.py DATA.json CERT.json [--strict]
--strict: exit 1 unless the certificate is exactly dual feasible (all rc*_m >= 0).
Prints JSON with the bound. Exit 1 on any malformed input.
"""
import hashlib, json, sys


def fail(msg):
    print(json.dumps({'ok': False, 'error': msg})); sys.exit(1)


def main(argv):
    if len(argv) < 3: fail('usage: check_dual.py DATA.json CERT.json [--strict]')
    strict = '--strict' in argv[3:]
    raw = open(argv[1], 'rb').read()
    data = json.loads(raw)
    sizes = data['input']['capacities']
    W = data['parameters']['max_group_capacity']
    L = data['parameters']['fixed_preparation_time_minutes']
    cert = json.loads(open(argv[2], 'rb').read())
    if cert.get('data_sha256') != hashlib.sha256(raw).hexdigest(): fail('data hash mismatch')
    n = cert['n']
    for name, v in (('n', n), ('W', W), ('L', L), ('D', cert['D']), ('cW', cert['W']), ('cL', cert['L'])):
        if type(v) is not int: fail(f'{name} not an integer')
    if cert['W'] != W or cert['L'] != L: fail('W/L mismatch with data')
    D = cert['D']
    if D <= 0: fail('D must be positive')
    if not 1 <= n <= len(sizes): fail('bad n')
    c = sizes[:n]
    if any(type(x) is not int or x < 0 or x > W for x in c): fail('bad size (non-int, negative or > W)')
    if type(W) is not int or W < 0 or L < 0: fail('bad W/L')
    pi, sigma = cert['pi'], cert['sigma']
    if type(pi) is not list or type(sigma) is not list or len(pi) != n or len(sigma) != n:
        fail('pi/sigma must be lists of length n')
    if any(type(v) is not int for v in pi) or any(type(v) is not int for v in sigma): fail('non-integer entry')
    if any(v < 0 for v in sigma): fail('sigma must be >= 0')

    # r_t computed here from the data
    r = [0] * n; S = 0
    for t in range(n - 1, -1, -1):
        S += c[t]
        r[t] = max(1, (S + W - 1) // W)

    # exact pricing: best[w] = K over items processed so far, capacity <= w (monotone in w)
    best = [0] * (W + 1)
    nu = 0; neg_total = 0; min_rc = None; nviol = 0
    for m in range(n):
        nu += sigma[m]
        rc = D * (L + 1 + m) - nu - pi[m] - best[W - c[m]]
        if min_rc is None or rc < min_rc: min_rc = rc
        if rc < 0:
            neg_total += rc; nviol += 1
        p = pi[m]; cm = c[m]
        if p > 0:
            for w in range(W, cm - 1, -1):
                cand = best[w - cm] + p
                if cand > best[w]: best[w] = cand
    V = sum(pi) + sum(s * x for s, x in zip(sigma, r)) + neg_total
    lb = -((-V) // D)  # ceil(V / D)
    feasible = nviol == 0
    out = {'ok': feasible or not strict, 'n': n, 'W': W, 'L': L, 'D': D,
           'data_sha256': cert['data_sha256'], 'cert_sha256': hashlib.sha256(open(argv[2], 'rb').read()).hexdigest(),
           'dual_feasible': feasible, 'violated_m': nviol,
           'min_reduced_cost': f'{min_rc}/{D}', 'value': f'{V}/{D}', 'lb': lb,
           'volume_lb': L * r[0] + sum(r)}
    print(json.dumps(out))
    sys.exit(0 if out['ok'] else 1)


if __name__ == '__main__':
    main(sys.argv)
