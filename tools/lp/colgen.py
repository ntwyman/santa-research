"""Column generation for the set-partitioning LP of the ordered capacitated partition problem.

Master (covering form; equivalent LP value because the column family is closed under
taking nonempty subsets and cost is monotone):
    min  sum_g (L+1+max g) x_g
    s.t. sum_{g ∋ i} x_g >= 1                     (pi_i >= 0)          i = 0..n-1
  [--cuts] suffix-count cuts  B_t := sum_{g: max g >= t} x_g >= r_t := max(1, ceil(S_t/W)),
         modelled with link rows  sum_{g: max g = m} x_g - z_m + z_{m+1} = 0  (lambda_m),
         z_t >= r_t.  Then nu_m := lambda_m = sum_{t<=m} sigma_t with sigma_t = lambda_t - lambda_{t-1}.
    x >= 0.
Exact pricing: for each m, min_{g: max g = m} rc_g = (L+1+m) - nu_m - pi_m - KS_m(W - c_m), KS_m = best
pi-weight subset of {0..m-1} (pi_i > 0 only) with size <= capacity; incremental 0/1 knapsack, O(nW).

Output: certificate (pi, sigma) as integers over denominator D, repaired to exact dual feasibility
by one increasing-m pass (lowering pi_m by its exact violation), plus LP stats; optional integer
plan from a MIP on generated columns (an upper bound once validated by validation/check.py).
This file is solver code; tools/lpcert/check_dual.py is the independent checker (no shared code).
"""
import argparse, hashlib, json, math, sys, time
from fractions import Fraction
import numpy as np
import highspy


def load(path, n, sample):
    raw = open(path, 'rb').read()
    d = json.loads(raw)
    c = d['input']['capacities']
    W = d['parameters']['max_group_capacity']; L = d['parameters']['fixed_preparation_time_minutes']
    if n: c = c[:n]
    return c, W, L, hashlib.sha256(raw).hexdigest()


def suffix_rhs(c, W):
    r = [0] * len(c); S = 0
    for t in range(len(c) - 1, -1, -1):
        S += c[t]; r[t] = max(1, -(-S // W))
    return r


def volume_lb(c, W, L):
    r = suffix_rhs(c, W)
    return L * r[0] + sum(r)


class Pricer:
    def __init__(self, c, W, L):
        self.c = np.array(c, dtype=np.int64); self.n = len(c); self.W = W; self.L = L
        self.take = np.zeros((self.n, W + 1), dtype=bool)

    def run(self, pi, nu):
        """Float pricing. Returns rc[m] and a function to extract the argmin column for m."""
        n, W, L, c = self.n, self.W, self.L, self.c
        dp = np.zeros(W + 1); take = self.take; take[:] = False
        rc = np.empty(n)
        for m in range(n):
            cm = int(c[m])
            rc[m] = (L + 1 + m) - nu[m] - pi[m] - dp[W - cm]
            p = pi[m]
            if p > 1e-12:
                cand = dp[:W + 1 - cm] + p
                mask = cand > dp[cm:] + 1e-12
                take[m, cm:] = mask
                dp[cm:] = np.where(mask, cand, dp[cm:])
        return rc

    def column(self, m):
        w = self.W - int(self.c[m]); g = [m]
        for j in range(m - 1, -1, -1):
            if self.take[j, w]:
                g.append(j); w -= int(self.c[j])
        return sorted(g)


def exact_repair(c, W, L, r, pi_num, sig_num, D):
    """Exact integer pass: nu_m = sum_{t<=m} sigma_t; for m increasing compute exact
    rc*_m = D(L+1+m) - nu_m - pi_m - KS_m(W - c_m) with KS over items i<m with pi_i>0;
    if rc*_m < 0 lower pi_m by -rc*_m (only raises later reduced costs). Returns repaired pi,
    total repair amount."""
    n = len(c); pi = list(pi_num); dp = [0] * (W + 1); nu = 0; repaired = 0
    for m in range(n):
        nu += sig_num[m]
        cm = c[m]
        rcm = D * (L + 1 + m) - nu - pi[m] - dp[W - cm]
        if rcm < 0:
            pi[m] += rcm; repaired -= rcm
        p = pi[m]
        if p > 0:
            for w in range(W, cm - 1, -1):
                v = dp[w - cm] + p
                if v > dp[w]: dp[w] = v
    return pi, repaired


def solve(c, W, L, cuts, max_iter, tlim, mip_time, stab):
    n = len(c); r = suffix_rhs(c, W)
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
    inf = highspy.kHighsInf
    # rows: cover 0..n-1 ; link n..2n-1 (if cuts)
    lo = [1.0] * n + ([0.0] * n if cuts else []); up = [inf] * n + ([0.0] * n if cuts else [])
    h.addRows(len(lo), np.array(lo), np.array(up), 0, np.array([], dtype=np.int32),
              np.array([], dtype=np.int32), np.array([]))
    if cuts:  # z_t columns: -1 in link row t, +1 in link row t-1
        for t in range(n):
            idx = [n + t] + ([n + t - 1] if t > 0 else []); val = [-1.0] + ([1.0] if t > 0 else [])
            h.addCol(0.0, float(r[t]), inf, len(idx), np.array(idx, dtype=np.int32), np.array(val))
    nz = n if cuts else 0
    cols = []

    def add(g):
        m = max(g); idx = list(g) + ([n + m] if cuts else [])
        h.addCol(float(L + 1 + m), 0.0, inf, len(idx), np.array(idx, dtype=np.int32), np.ones(len(idx)))
        cols.append(g)

    for m in range(n):
        add([m])
    pricer = Pricer(c, W, L)
    hist = []; t0 = time.time(); centre = None; it = 0
    best_lag = -math.inf; best_dual = None
    while it < max_iter and time.time() - t0 < tlim:
        it += 1
        h.run()
        obj = h.getInfo().objective_function_value
        y = np.array(h.getSolution().row_dual)
        pi = np.maximum(y[:n], 0.0)
        nu = y[n:] if cuts else np.zeros(n)
        if cuts:  # enforce sigma >= 0 (nu nondecreasing from 0) for a valid Lagrangian point
            nu = np.maximum.accumulate(np.maximum(nu, 0.0))
        # Wentges smoothing around best Lagrangian point
        if stab > 0 and centre is not None:
            pi_s = stab * centre[0] + (1 - stab) * pi; nu_s = stab * centre[1] + (1 - stab) * nu
        else:
            pi_s, nu_s = pi, nu
        rc = pricer.run(pi_s, nu_s)
        sig = np.diff(np.concatenate([[0.0], nu_s]))
        lag = pi_s.sum() + (sig * np.array(r)).sum() + np.minimum(rc, 0).sum()
        if lag > best_lag:
            best_lag = lag; best_dual = (pi_s.copy(), nu_s.copy()); centre = best_dual
        neg = np.nonzero(rc < -1e-9)[0]
        hist.append((it, round(time.time() - t0, 2), obj, lag, int(len(neg)), len(cols)))
        if len(neg) == 0:
            if stab > 0 and (pi_s is not pi):
                # misprice under smoothing: price at the true LP duals before concluding
                rc2 = pricer.run(pi, nu)
                neg2 = np.nonzero(rc2 < -1e-9)[0]
                if len(neg2) == 0:
                    best_dual = (pi.copy(), nu.copy()); break
                for m in neg2:
                    add(pricer.column(int(m)))
                centre = (pi.copy(), nu.copy())
                continue
            best_dual = (pi.copy(), nu.copy()); break
        for m in neg:
            add(pricer.column(int(m)))
    h.run(); lp_obj = h.getInfo().objective_function_value
    converged = hist[-1][4] == 0
    res = dict(n=n, cuts=cuts, iterations=it, columns=len(cols), lp_obj=lp_obj, converged=converged,
               seconds=round(time.time() - t0, 2), best_lag_float=best_lag, history=hist)
    plan = None
    if mip_time > 0:
        nc = h.getNumCol()
        for j in range(nz, nc):
            h.changeColIntegrality(j, highspy.HighsVarType.kInteger)
        h.setOptionValue('time_limit', float(mip_time)); h.setOptionValue('mip_rel_gap', 0.0)
        h.run()
        xs = h.getSolution().col_value
        chosen = [cols[j - nz] for j in range(nz, nc) if xs[j] > 0.5]
        seen = set(); plan = []
        for g in sorted(chosen, key=lambda g: -max(g)):
            gg = [i for i in g if i not in seen]; seen.update(gg)
            if gg: plan.append(gg)
        res['mip_status'] = h.modelStatusToString(h.getModelStatus())
        res['mip_obj'] = sum(L + 1 + max(g) for g in plan)
        res['mip_bound'] = h.getInfo().mip_dual_bound
    return res, best_dual, plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('data'); ap.add_argument('--n', type=int, default=0)
    ap.add_argument('--cuts', action='store_true'); ap.add_argument('--max-iter', type=int, default=10000)
    ap.add_argument('--tlim', type=float, default=200); ap.add_argument('--mip', type=float, default=0)
    ap.add_argument('--stab', type=float, default=0.0); ap.add_argument('--D', type=int, default=2 ** 24)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    c, W, L, sha = load(a.data, a.n, False)
    r = suffix_rhs(c, W)
    res, (pi, nu), plan = solve(c, W, L, a.cuts, a.max_iter, a.tlim, a.mip, a.stab)
    D = a.D
    pi_num = [max(0, math.floor(p * D)) for p in pi]
    nu_num = [max(0, math.floor(v * D)) for v in nu]
    nu_num = list(np.maximum.accumulate(nu_num)) if nu_num else nu_num
    sig_num = [int(nu_num[0])] + [int(nu_num[t] - nu_num[t - 1]) for t in range(1, len(c))]
    if not a.cuts: sig_num = [0] * len(c)
    pi_rep, repaired = exact_repair(c, W, L, r, pi_num, sig_num, D)
    num = sum(pi_rep) + sum(s * rt for s, rt in zip(sig_num, r))
    lb = -(-num // D)
    res.update(data_sha256=sha, W=W, L=L, volume_lb=volume_lb(c, W, L), D=D,
               cert_value=str(Fraction(num, D)), cert_lb=lb, repair_total=str(Fraction(repaired, D)))
    cert = dict(data_sha256=sha, n=len(c), W=W, L=L, D=D, pi=pi_rep, sigma=sig_num)
    json.dump(cert, open(a.out + '.cert.json', 'w'))
    if plan is not None:
        json.dump(plan, open(a.out + '.plan.json', 'w'))
    hist = res.pop('history')
    json.dump(dict(res, history=hist), open(a.out + '.res.json', 'w'))
    print(json.dumps(res))


if __name__ == '__main__':
    main()
