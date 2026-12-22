#!/usr/bin/env python3
"""Independent verification of G2 counterexamples to Claim F15 (research/A1b/README.md).

Reproduces:
  - CE1:  9-item pure multiples-of-5 instance (r=0, w=0 everywhere, no ties at cut),
          K=2, H=C=4, where literal exact cost-to-go ranking (cost + exact_ctg)
          gives 55 > 53 (R7 cost-ranked), vs OPT = 58.
  - CE1b: 7-item minimal pure multiples-of-5 instance (r=0, w=0, no ties at cut),
          K=2, H=C=4, where keeping fewest-slot state (or empty kept set at i=2)
          gives 33 (= OPT) > 30 (R7 cost-ranked).
  - CE2:  6-item single-trim instance with size-2 items, K=4, H=C=4, where a
          single trim occurs at i=1 (exact 1-step continuation afterwards) and
          keeping two r=0 states instead of {r=0, r=3} gives 23 > 22 (R7 cost-ranked),
          vs OPT = 24.

Checks every R7 baseline against compiled tools/r7/levels.cpp (assertions enabled)
and every exact optimum against tools/oracle/exact.py (both solve and enumerate_optimum).
"""

import subprocess
import sys
import tempfile
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools", "oracle"))
import exact

INF = 10**9


def add_slot(slots_tuple, x):
    """Exact replica of tools/r7/levels.cpp::add."""
    if x == 0:
        return slots_tuple
    lst = list(slots_tuple)
    if len(lst) == 10:
        last = lst[9]
        second = lst[8]
        if x <= second:
            lst = lst[:9]
            x = x + last
        else:
            lst = list(add_slot(tuple(lst[:8]), last + second))
    pos = 0
    while pos < len(lst) and lst[pos] > x:
        pos += 1
    lst.insert(pos, x)
    return tuple(lst)


def r7_dp(c, K, H=4, C=4, select_fn=None):
    """Exact replica of tools/r7/levels.cpp with pluggable trim selection.

    select_fn(i, e, states, K, layer_slack) -> (kept, discarded), where each state
    is (credit, slots_tuple, cost, waste). Discarded states are pooled identically
    to levels.cpp (min cost and min waste per credit class r).
    Returns (bound, trim_log).
    """
    n = len(c)
    cur = [[] for _ in range(H)]
    cur[0].append((0, (), 0, 0))
    far = [[INF, INF] for _ in range(5)]
    slack = 0
    base = 0
    trim_log = []

    for i in range(n - 1, -1, -1):
        ci = c[i]
        rise = 1 if ci > slack else 0
        u = 1 if i > 0 else 4
        slack += 100 * rise - ci
        if rise:
            base += i + 4

        nxt = [{} for _ in range(H)]
        f = [[INF, INF] for _ in range(5)]

        def put(e, r, slots, cost, w):
            key = (r, slots)
            if key in nxt[e]:
                oc, ow = nxt[e][key]
                nxt[e][key] = (min(oc, cost), min(ow, w))
            else:
                nxt[e][key] = (cost, w)

        def push_far(r, v, w):
            f[r][0] = min(f[r][0], v + C * u)
            f[r][1] = min(f[r][1], w)

        for r in range(5):
            if far[r][0] < INF:
                def advance(credit, inc, r=r):
                    w = far[r][1] + inc
                    push_far(credit, far[r][0], w)
                    if rise and slack + 100 * (H - 1) >= 2 * credit + w:
                        q = (slack + 100 * (H - 1) - 2 * credit - w) // 5
                        sl = (q,) if q > 0 else ()
                        put(H - 1, credit, sl, far[r][0] + (H - 1) * u, w)

                if ci != 2:
                    advance(r, 0)
                elif r > 0:
                    advance(r - 1, 0)
                else:
                    advance(1, 1)
                    advance(4, 0)

        for e in range(H):
            for (credit, slots, v, st_waste) in cur[e]:
                t = e - rise
                if ci == 2 and credit > 0:
                    assert t >= 0
                    put(t, credit - 1, slots, v + t * u, st_waste)
                    continue

                def place(x, rem, slots=slots, v=v, st_waste=st_waste, t=t):
                    w = st_waste + (1 if (ci == 2 and x == 1) else 0)
                    if t >= 0:
                        j = 0
                        while j < len(slots) and slots[j] > x:
                            j += 1
                        if j < len(slots) and slots[j] == x:
                            put(t, rem, slots[:j] + slots[j + 1 :], v + t * u, w)
                            return
                        last = -1
                        for a in range(j):
                            rv = slots[a]
                            if rv == last:
                                continue
                            last = rv
                            put(t, rem, add_slot(slots[:a] + slots[a + 1 :], rv - x), v + t * u, w)
                    if t + 1 == H:
                        push_far(rem, v, w)
                    else:
                        put(t + 1, rem, add_slot(slots, 20 - x), v + (t + 1) * u, w)

                if ci == 2:
                    place(1, 1)
                    place(2, 4)
                else:
                    place(ci // 5, credit)

        far = f
        new_cur = []
        for e in range(H):
            st_list = sorted(
                [(r, sl, cost, w) for (r, sl), (cost, w) in nxt[e].items()],
                key=lambda s: (s[2], s[0], s[1]),
            )
            if len(st_list) > K:
                layer_slack = slack + 100 * e
                costs_sorted = sorted(st[2] for st in st_list)
                cut = costs_sorted[K - 1]
                r7_kept_count = sum(1 for st in st_list if st[2] < cut)
                if select_fn is None:
                    kept = [st for st in st_list if st[2] < cut]
                    disc = [st for st in st_list if st[2] >= cut]
                else:
                    kept, disc = select_fn(i, e, st_list, K, layer_slack)
                    # Enforce kept count <= R7's kept count (and <= K - 1), disjoint partition
                    assert len(kept) <= r7_kept_count <= K - 1
                    assert len(kept) + len(disc) == len(st_list)
                cheapest = [INF] * 5
                least = [INF] * 5
                for (r, sl, cost, w) in disc:
                    cheapest[r] = min(cheapest[r], cost)
                    least[r] = min(least[r], w)
                pooled = []
                for r in range(5):
                    if cheapest[r] < INF:
                        w = least[r]
                        assert layer_slack >= 2 * r + w
                        assert (layer_slack - 2 * r - w) % 5 == 0
                        q = (layer_slack - 2 * r - w) // 5
                        sl = (q,) if q > 0 else ()
                        pooled.append((r, sl, cheapest[r], w))
                trim_log.append((i, e, len(st_list), len(kept), len(pooled)))
                new_cur.append(list(kept) + pooled)
            else:
                new_cur.append(st_list)
        cur = new_cur

    ans = min([far[r][0] for r in range(5)] + [st[2] for e in range(H) for st in cur[e]])
    return base + ans, trim_log


def exact_ctg(c, start_i, e0, r0, slots0, w0, H=4, C=4):
    """Exact untrimmed R7 remaining cost from state (e0, r0, slots0, w0) after index start_i."""
    cur = [[] for _ in range(H)]
    cur[e0].append((r0, slots0, 0, w0))
    far = [[INF, INF] for _ in range(5)]
    slack = 0
    for idx in range(len(c) - 1, start_i - 1, -1):
        rise = 1 if c[idx] > slack else 0
        slack += 100 * rise - c[idx]
    for i in range(start_i - 1, -1, -1):
        ci = c[i]
        rise = 1 if ci > slack else 0
        u = 1 if i > 0 else 4
        slack += 100 * rise - ci
        nxt = [{} for _ in range(H)]
        f = [[INF, INF] for _ in range(5)]

        def put(e, r, sl, cost, w):
            k = (r, sl)
            if k in nxt[e]:
                oc, ow = nxt[e][k]
                nxt[e][k] = (min(oc, cost), min(ow, w))
            else:
                nxt[e][k] = (cost, w)

        def push_far(r, v, w):
            f[r][0] = min(f[r][0], v + C * u)
            f[r][1] = min(f[r][1], w)

        for r in range(5):
            if far[r][0] < INF:
                def advance(credit, inc, r=r):
                    w = far[r][1] + inc
                    push_far(credit, far[r][0], w)
                    if rise and slack + 100 * (H - 1) >= 2 * credit + w:
                        q = (slack + 100 * (H - 1) - 2 * credit - w) // 5
                        sl = (q,) if q > 0 else ()
                        put(H - 1, credit, sl, far[r][0] + (H - 1) * u, w)

                if ci != 2:
                    advance(r, 0)
                elif r > 0:
                    advance(r - 1, 0)
                else:
                    advance(1, 1)
                    advance(4, 0)

        for e in range(H):
            for (credit, sl, v, st_waste) in cur[e]:
                t = e - rise
                if ci == 2 and credit > 0:
                    put(t, credit - 1, sl, v + t * u, st_waste)
                    continue

                def place(x, rem, sl=sl, v=v, st_waste=st_waste, t=t):
                    w = st_waste + (1 if (ci == 2 and x == 1) else 0)
                    if t >= 0:
                        j = 0
                        while j < len(sl) and sl[j] > x:
                            j += 1
                        if j < len(sl) and sl[j] == x:
                            put(t, rem, sl[:j] + sl[j + 1 :], v + t * u, w)
                            return
                        last = -1
                        for a in range(j):
                            rv = sl[a]
                            if rv == last:
                                continue
                            last = rv
                            put(t, rem, add_slot(sl[:a] + sl[a + 1 :], rv - x), v + t * u, w)
                    if t + 1 == H:
                        push_far(rem, v, w)
                    else:
                        put(t + 1, rem, add_slot(sl, 20 - x), v + (t + 1) * u, w)

                if ci == 2:
                    place(1, 1)
                    place(2, 4)
                else:
                    place(ci // 5, credit)
        far = f
        cur = [[(r, sl, cost, w) for (r, sl), (cost, w) in nxt[e].items()] for e in range(H)]
    return min([far[r][0] for r in range(5)] + [st[2] for e in range(H) for st in cur[e]])


def run_levels_cpp(levels_bin, c, K, H=4, C=4):
    inp = f"{len(c)}\n" + " ".join(map(str, c)) + "\n"
    out = subprocess.check_output([levels_bin, str(K), str(H), str(C)], input=inp, text=True)
    return int(out.strip())


def main():
    levels_bin = sys.argv[1] if len(sys.argv) > 1 else None

    # --- CE1: 9-item pure multiples-of-5, literal exact cost-to-go ranking ---
    c1 = [60, 85, 75, 70, 90, 85, 75, 20, 35]
    opt1, grp1 = exact.solve(c1)
    assert opt1 == exact.enumerate_optimum(c1) == 58
    r7_1, log_r7_1 = r7_dp(c1, 2, 4, 4, None)
    r7_1_inf, _ = r7_dp(c1, 1000, 4, 4, None)
    assert r7_1 == 53 and r7_1_inf == 58

    def sel_ctg_c1(i, e, slist, K, lslack):
        scored = sorted(slist, key=lambda s: (s[2] + exact_ctg(c1, i, e, s[0], s[1], s[3]), s[2], s[1]))
        return scored[: K - 1], scored[K - 1 :]

    alt_1, log_alt_1 = r7_dp(c1, 2, 4, 4, sel_ctg_c1)
    assert alt_1 == 55 and r7_1 < alt_1 <= opt1
    if levels_bin:
        assert run_levels_cpp(levels_bin, c1, 2) == r7_1
        assert run_levels_cpp(levels_bin, c1, 1000) == r7_1_inf
    print(f"[PASS] CE1  (no-2s, cost+exact_ctg): K=2, R7={r7_1}, alt={alt_1}, untrimmed={r7_1_inf}, OPT={opt1}, trims R7={len(log_r7_1)} vs alt={len(log_alt_1)}")

    # --- CE1b: 7-item minimal pure multiples-of-5 ---
    c1b = [65, 60, 95, 35, 65, 5, 60]
    opt1b, grp1b = exact.solve(c1b)
    assert opt1b == exact.enumerate_optimum(c1b) == 33
    r7_1b, log_r7_1b = r7_dp(c1b, 2, 4, 4, None)
    r7_1b_inf, _ = r7_dp(c1b, 1000, 4, 4, None)
    assert r7_1b == 30 and r7_1b_inf == 33

    def sel_len_asc(i, e, slist, K, lslack):
        ordered = sorted(slist, key=lambda s: (len(s[1]), s[2], s[1]))
        return ordered[: K - 1], ordered[K - 1 :]

    alt_1b, log_alt_1b = r7_dp(c1b, 2, 4, 4, sel_len_asc)
    assert alt_1b == 33 and r7_1b < alt_1b == opt1b
    if levels_bin:
        assert run_levels_cpp(levels_bin, c1b, 2) == r7_1b
        assert run_levels_cpp(levels_bin, c1b, 1000) == r7_1b_inf
    print(f"[PASS] CE1b (no-2s, minimal 7-item): K=2, R7={r7_1b}, alt={alt_1b}, untrimmed={r7_1b_inf}, OPT={opt1b}, trims R7={len(log_r7_1b)} vs alt={len(log_alt_1b)}")

    # --- CE2: 6-item single-trim with size-2 items (per-credit pooling) ---
    c2 = [60, 80, 90, 2, 65, 2]
    opt2, grp2 = exact.solve(c2)
    assert opt2 == exact.enumerate_optimum(c2) == 24
    r7_2, log_r7_2 = r7_dp(c2, 4, 4, 4, None)
    r7_2_inf, _ = r7_dp(c2, 1000, 4, 4, None)
    assert r7_2 == 22 and r7_2_inf == 24 and len(log_r7_2) == 1

    def sel_c2(i, e, slist, K, lslack):
        # Keep the two cheapest r=0 states: (0,(6,4,2),cost=0) and (0,(7,4,1),cost=2)
        # Same kept count (2) as R7's strict `< cut` rule at K=4 (cut=2).
        keep_keys = {(0, (6, 4, 2)), (0, (7, 4, 1))}
        return [s for s in slist if (s[0], s[1]) in keep_keys], [s for s in slist if (s[0], s[1]) not in keep_keys]

    alt_2, log_alt_2 = r7_dp(c2, 4, 4, 4, sel_c2)
    assert alt_2 == 23 and r7_2 < alt_2 <= opt2 and len(log_alt_2) == 1
    if levels_bin:
        assert run_levels_cpp(levels_bin, c2, 4) == r7_2
        assert run_levels_cpp(levels_bin, c2, 1000) == r7_2_inf
    print(f"[PASS] CE2  (single-trim, 2s/credit): K=4, R7={r7_2}, alt={alt_2}, untrimmed={r7_2_inf}, OPT={opt2}, trims R7={len(log_r7_2)} vs alt={len(log_alt_2)}")


if __name__ == "__main__":
    main()
