# E-A3-2 — Scaling probes: full-instance exact pricing and Lagrangian subgradient

**Question (A3 Q3).** Can the 300k LP be solved or approximately dual-solved with exact pricing?

**Source revision.** `tools/lp/scale_bench.py`, `tools/lp/subgrad.py`, `tools/lp/timeit.py`,
`tools/lpcert/check_dual.py` at commit `009bee3`. Image `santa-research-compute:1`, run.sh defaults.

## Run 1 — full-instance pricing pass and checker cost
`compute/run.sh . OUT 'python tools/lp/scale_bench.py data/santas_list_capacities.json /out'` then
`python tools/lp/timeit.py python -I tools/lpcert/check_dual.py data/santas_list_capacities.json /out/{vol,dense}.cert.json`.

| measurement (n = 300,000, W = 100) | CPU |
|---|---:|
| float pricing pass, numpy (one vector op per item) | 1.02 s |
| one column traceback | 0.001 s |
| exact integer pricing pass in checker, π = 0 (volume certificate) | 0.2 s |
| exact integer pricing pass in checker, all 300k π > 0 (2.35·10^7 knapsack updates) | 1.0 s (host: 0.88 s) |

`vol.cert.json` (π = 0, σ = (L+1,1,…,1), sha256 `89c661ba…b7b9`): checker returns `lb = 10,245,575,846`,
dual feasible — exactly the independently verified volume LB (sanity check of the checker at full scale).
`dense.cert.json` (sha256 `9fd23bc5…9155`, timing only): not dual feasible, Lagrangian value 10,244,579,314
(< volume, as expected for an arbitrary π). Both regenerable; not committed (≈2–3 MB).

## Run 2 — projected subgradient (Polyak) on the Lagrangian dual, from the volume point
`python tools/lp/subgrad.py DATA [--n 1000] --target T --tlim 60 [--lam0 0.1 --stall 200 --lammin 0.001] --out /out/X`
Target T = known UB (944 sample; 115,545 1k). Persistent-pointer traceback keeps a pass O(nW).

| instance | variant | iters | CPU | best Lagrangian | certified LB (checker) | LP+V optimum |
|---|---|---:|---:|---:|---:|---:|
| sample | λ0=1, halve after 20 stalls | 14,049 | 8 s | 932.007 | 933 | 938.90 |
| 1k | λ0=1, halve after 20 stalls | 13,742 | 60 s | 115,091.000 | 115,091 (= volume) | 115,199.02 |
| 1k | λ0=0.1, halve after 200, λ ≥ 0.001 | 11,555 | 60 s | 115,091.000 | 115,091 (= volume) | 115,199.02 |

Certificates: sg100 `ca51ab15…ace85`, sg1k = sg1kb `4cf33c7b…558a` (committed in E-A3-1/certs).
**Negative result (empirical, implementation-level):** plain subgradient from the volume point makes no
progress on 1k. Mechanism: at the volume point every rc*_m = 0 exactly (massively degenerate kink); any
step makes hundreds of columns negative and the Lagrangian drops. Stabilised methods (bundle / proximal
column generation / warm start from LP duals) would be needed. Not pursued further (see research note).

**Resources.** Run 1 ≈ 3 CPU-s; Run 2 ≈ 128 CPU-s.
