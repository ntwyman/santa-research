"""Q3 probe: projected subgradient (Polyak step) on the Lagrangian dual of the LP with suffix cuts,
using exact O(nW) pricing and persistent-pointer traceback (O(|g|) per column, so a full pass stays
O(nW) even at n = 300k).  Lagrangian (valid for any pi, any sigma >= 0, see check_dual.py):
    Lag(pi, sigma) = sum pi + sum sigma_t r_t + sum_m min(0, rc*_m).
Supergradient: d/dpi_i = 1 - #{m: rc*_m < 0, i in g*_m};  d/dsigma_t = r_t - #{m >= t: rc*_m < 0}.
Start at the volume point (pi = 0, sigma = (L+1, 1, ..., 1)), whose value is the volume LB.
Writes the best point as an exact certificate (same exact repair as colgen) for tools/lpcert.
"""
import argparse, json, math, sys, time
from fractions import Fraction
import numpy as np
sys.path.insert(0, '/work/tools/lp')
from colgen import load, suffix_rhs, volume_lb, exact_repair


def price(c, W, L, pi, nu):
    n = len(c); dp = np.zeros(W + 1); node = np.full(W + 1, -1, dtype=np.int64)
    item = np.empty(n * (W + 1), dtype=np.int64); prev = np.empty(n * (W + 1), dtype=np.int64); k = 0
    rc = np.empty(n); head = np.empty(n, dtype=np.int64)
    for m in range(n):
        cm = c[m]
        rc[m] = (L + 1 + m) - nu[m] - pi[m] - dp[W - cm]; head[m] = node[W - cm]
        p = pi[m]
        if p > 1e-12:
            cand = dp[:W + 1 - cm] + p
            mask = cand > dp[cm:] + 1e-12
            ws = np.nonzero(mask)[0]
            if len(ws):
                ids = np.arange(k, k + len(ws)); item[ids] = m; prev[ids] = node[ws]  # old pointers
                k += len(ws)
                dp[cm:] = np.where(mask, cand, dp[cm:])
                node[ws + cm] = ids
    return rc, head, item, prev


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('data'); ap.add_argument('--n', type=int, default=0)
    ap.add_argument('--target', type=float, required=True); ap.add_argument('--tlim', type=float, default=60)
    ap.add_argument('--out', required=True); ap.add_argument('--D', type=int, default=2 ** 24)
    ap.add_argument('--lam0', type=float, default=1.0); ap.add_argument('--stall', type=int, default=20)
    ap.add_argument('--lammin', type=float, default=0.0)
    a = ap.parse_args()
    c, W, L, sha = load(a.data, a.n, False); n = len(c); r = np.array(suffix_rhs(c, W), dtype=float)
    pi = np.zeros(n); sig = np.ones(n); sig[0] = L + 1
    lam = a.lam0; best = -math.inf; bestpt = None; stall = 0; t0 = time.process_time(); it = 0; log = []
    while time.process_time() - t0 < a.tlim:
        it += 1
        nu = np.cumsum(sig)
        rc, head, item, prev = price(c, W, L, pi, nu)
        neg = np.nonzero(rc < 0)[0]
        val = pi.sum() + (sig * r).sum() + rc[neg].sum()
        gpi = np.ones(n); cnt = np.zeros(n)
        for m in neg:
            gpi[m] -= 1; cnt[m] += 1; j = head[m]
            while j >= 0:
                gpi[item[j]] -= 1; j = prev[j]
        gsig = r - np.cumsum(cnt[::-1])[::-1]
        if val > best + 1e-9:
            best = val; bestpt = (pi.copy(), sig.copy()); stall = 0
        else:
            stall += 1
            if stall >= a.stall: lam = max(lam / 2, a.lammin); stall = 0
        if it % 50 == 1: log.append((it, round(time.process_time() - t0, 1), round(val, 3), round(best, 3), lam))
        gg = (gpi ** 2).sum() + (gsig ** 2).sum()
        if gg == 0: break
        step = lam * (a.target - val) / gg
        pi = np.maximum(pi + step * gpi, 0.0); sig = np.maximum(sig + step * gsig, 0.0)
    pi_b, sig_b = bestpt; D = a.D
    pi_num = [math.floor(p * D) for p in pi_b]; sig_num = [math.floor(s * D) for s in sig_b]
    pi_rep, repaired = exact_repair(c, W, L, None, pi_num, sig_num, D)
    num = sum(pi_rep) + sum(s * rt for s, rt in zip(sig_num, suffix_rhs(c, W)))
    res = dict(n=n, iterations=it, cpu_s=round(time.process_time() - t0, 1), best_float=best,
               cert_lb=-(-num // D), volume_lb=volume_lb(c, W, L), repair=str(Fraction(repaired, D)), log=log)
    json.dump(dict(data_sha256=sha, n=n, W=W, L=L, D=D, pi=pi_rep, sigma=sig_num), open(a.out + '.cert.json', 'w'))
    json.dump(res, open(a.out + '.res.json', 'w')); print(json.dumps(res))


if __name__ == '__main__':
    main()
