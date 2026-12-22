# E-A1-01 · R7 gap profile, window K-scaling and three trim refinements

**Hypotheses.** (a) The R7 (K=2048) bound is consistent with v14 at every suffix: partial LB ≤ v14's partial excess.
(b) The 6,019 gap is mostly trim loss, so it should shrink with K on suffix windows. (c) Each of three sound trim
refinements beats raw K at equal CPU: Pareto (cost, waste) pooling, dominance-filtered pooling, and graded coarsening.

**Source.** santai@7faa387 `solvers/experiments/math/r7/levels.cpp` (sha256 5a152283…f480, author Nick Twyman/santai),
copied to `research/A1/code/levels_orig.cpp`. Variants in the same directory. Each adds instrumentation and
environment-gated trim changes only. Transitions are unchanged.

| file | sha256 | change |
|---|---|---|
| levels_partial.cpp | `0ff473355f99237aba1ed26fa8b1748f16d54d19212e279bae09f867db979b6f` | args `STOP PERIOD`; prints `P i minPartial trims fictPools wasteGap states` |
| levels_pareto.cpp | `1c79971a7390bb35db26cf34a6cf2ca31a43ea3076ad08d1ec2c42e24766d2b9` | `R7_PARETO`: Pareto (cost,w) in pools and aggregate |
| levels_dom.cpp | `af46957cff1e706b6995b6011f63d36d3337cb2f279815e0c36e1897fece2681` | `R7_DOM=M`: drop discarded states FFD-dominated by kept ones |
| levels_coarse.cpp | `08fe9546e675952290f2cca2f3637a3164157a7436d3b42b162ab84bc76ed29c` | `R7_COARSE=k R7_K2=K2`: graded coarsening (bug-fixed version) |

Regression: every variant with its flag off returns the original output on the 100/1k/3k prefixes; levels_partial also reproduces the full-data value.

**Dataset and objective.** `data/santas_list_capacities.json` (sha256 1cd1b759…778f), turned into `full.txt` (`n` then
the sizes; sha256 c9e5de11…02af9; regenerate with the snippet in `run1.sh`). The objective is the **suffix-partial
excess** `Σ_{t≥a} u_t x_t` on the original indices (an offset-preserving partial objective; `u_0 = 4` only when a = 0).
v14 (`data/santa_v14.json`, 92bcaac9…6a25) partials are computed by `research/A1/code/compare.py`. Windows are suffixes
[n−m, n). Their scan is identical to the start of the full scan.

**Commands.** Run from `/tmp/a1work` containing the .cpp files, `full.txt` and the drivers:
`compute/run.sh /tmp/a1work OUT 'python3 /work/drive.py K,H,C,STOP,PERIOD,TAG …'` (and `drive2/3/4.py` for the
variants; the last field is the variant flag). Image santa-research-compute:1 (a8caac3b8037), clang 14, -O3.
Deterministic, no seed.

**Resources** (child CPU seconds): full K=2048 189.2 s (wall 188.8). Windows 73.3. Pareto 20.2. Dom 15.1.
K=65536 + H5 59.9. Coarse 11.8 (buggy, discarded) + 17.4. **Total ≈ 389 CPU-s ≈ 6.5 CPU-min.**

## Results

* Full: **10,245,617,457** reproduced (partial 41,611; v14 47,630; gap 6,019). 0 violations of partial LB ≤ v14 partial
  over 600 checkpoints. Gap profile at a = 270k, 240k, …, 0: 561, 1124, 1699, 2360, 2931, 3427, 4023, 4582, 5379, 6019.
  Per-10k increments: min 114, mean 202, max 328.
* Window K-scaling (H=C=4): last 2k: 27 / 14 / 7 / 7 at K = 2048 / 8192 / 32768 / 65536. H=C=5 at K=8192 gives 14.
  Last 10k: 171 / 94 at K = 2048 / 8192.
* Refinements at K=2048 (gap on last 2k / last 10k): Pareto 27 / 168; Dom(M=64) 27 / 171; Coarse k=1, k=2 with
  K2=512: 28 / –, 26 / –; k=2 with K2=2048: 26.

**Verifier status.** The full-data bound matches the inherited value and the lead's E001 replay target. Variants are
sound by the arguments in `research/A1/routes.md` and r7-audit.md (author-checked only). **They were not run against
exact oracles.** None of them is proposed as a certificate.

**Interpretation.** (a) holds. (b) is supported on windows: about 2× less gap per 4× K, with a plateau at 7 on the 2k
window. (c) is falsified for all three refinements.

**Hazard found.** The first coarse build had a bug: a later `states.resize(j)` deleted the kept coarse states, i.e. an
unsound drop. It reported last-2k gap 4 and prefix gains of +38 and +206. It still satisfied LB ≤ v14 at every
checkpoint. Those outputs were discarded and the fixed run is what is stored. Lesson: consistency with v14 cannot
detect unsound pruning. DP changes require exact-oracle fixtures.

**Limitations.** Only suffix windows can be scaled cheaply, because the scan starts at n−1. Window behaviour may not
transfer to the full instance (route R1 gives the global test). Partial gaps are not additive pieces of the global gap.
