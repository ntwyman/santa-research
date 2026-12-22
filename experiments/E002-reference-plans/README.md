# E002 — External reference plans (reference only; NOT adoptable)

Nick, 2026-12-22: plans in `/Users/nick/*.json` "cannot be adopted or reused" but may be useful reference.
Policy (lead): never copy, merge, crossover or polish these plans; never cite them as our UB. Use only as
evidence about the problem (existence of better plans, where slack sits). Files are not copied into Git.

| File (outside repo) | SHA-256 | Valid (validation/check.py) | Groups | Cost | vs v14 |
|---|---|---|---:|---:|---:|
| `/Users/nick/marco_suson_solution.json` | 0ea98bc451641d7f01ea7bc8e1e1157408732cf4d469158406a21fff0c20cc3c | yes | 68,247 | **10,245,623,436** | **−40** |
| `/Users/nick/first_last_solution.json` | 1e84168dc256364d96a4198c8425f89dbe58b71f2275e01f1a67dfd8304901f2 | yes | 68,247 | 10,245,750,382 | +126,906 |

## Findings
- **v14 is not optimal**: a valid plan 40 min better exists (verified by our independent checker). The true optimum
  lies in [LB, 10,245,623,436]; if R7 is valid, remaining true gap ≤ 5,979 (we still hold only v14 as our UB).
- Excess decomposition (suffix-count identity): v14 excess 47,630, reference 47,590. Profiles B_t differ at 5,361 suffixes,
  but the *net* gain concentrates in few 1k windows: [111k,112k) −17, [59k,60k) −6, [125k,126k) −6, [46k,47k) −4,
  [0,1k) −3, [202k,203k) −3, … (32 windows nonzero; some are ±pairs that cancel).
  The two plans share only ~38k of 68,247 groups (30,712 differ), so the plans are structurally different
  globally while the cost difference is local.
- Interpretation: v14's "exhausted" neighbourhoods (windows ≤28 groups, block LNS on 200 selected blocks) missed localized
  improvements; at least ~17 min is available near index 111k. This is evidence for targeted local exact
  re-optimisation by our own methods, not a plan to copy.

Script: `compare.py` (this dir). Runtime < 5 s on host.
