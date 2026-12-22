# A3 — Set-partitioning LP and dual certificates (cycle 1)

Author: specialist A3 (claude-opus-5-5), branch `a3-lp`. Status: **H1 refuted on tested prefixes**;
certificate machinery delivered; one new hybrid hypothesis (H4) proposed. Nothing here is a global bound
above volume.

## 1. Certificate theorem (implemented by `tools/lpcert/check_dual.py`)

Data c_0..c_{n−1} (0 ≤ c_i ≤ W, integers), r_t = max(1, ⌈S_t/W⌉). For any π ∈ ℚ^n (any sign) and σ ∈ ℚ^n_{≥0},
with ν_m = Σ_{t≤m} σ_t and
rc*_m = min_{g feasible, max g = m} [(L+1+m) − ν_m − π(g)] = (L+1+m) − ν_m − π_m − K_m(W − c_m),
K_m(w) = max π-weight of a subset of {0..m−1} of total size ≤ w,

  every feasible partition P has F(P) ≥ ⌈ Σπ + Σσ_t r_t + Σ_m min(0, rc*_m) ⌉.

Proof: F(P) = Σ_g rc_g + Σ_g π(g) + Σ_g ν_{max g}; the second term is Σπ (partition); the third is
Σ_t σ_t B_t ≥ Σ σ_t r_t (B_t = #groups with max ≥ t; they hold all items ≥ t, so W·B_t ≥ S_t, and B_t ≥ 1);
distinct groups have distinct maxima, so Σ_g rc_g ≥ Σ_m min(0, rc*_m); F is an integer.
When all rc*_m ≥ 0 this is exact LP dual feasibility for LP+V (§2) and the bound is the dual objective.

Two consequences used throughout:
- **Any** (π, σ ≥ 0) is a valid certificate; infeasibility only costs the Σ min(0, rc*) term. Equivalently, one
  increasing-m pass that lowers π_m by its exact violation yields a strictly dual-feasible π with the same value
  (lowering π_m only raises later reduced costs). The solver emits such repaired certificates.
- Exact verification costs O(nW) integer operations: **≈1 CPU-s for the full 300k instance** (E-A3-2).
  π = 0, σ = (L+1,1,…,1) reproduces the volume LB 10,245,575,846 exactly.

The checker is pure-Python integers, shares no code with `tools/lp`, recomputes r_t and the data hash itself, and
is tested against brute force on 600 tiny random instances (`tools/lpcert/test_check_dual.py`). It covers
standalone prefixes only (no offset objective). **For A2:** attack surfaces are the theorem itself, the
knapsack recursion (0/1, capacity "≤ w", zero-size items), sign handling of π, and input validation.

## 2. Formulations and results (E-A3-1)

LP: covering form of set partitioning (equal value since columns are subset-closed and cost monotone).
LP+V: LP plus suffix-count cuts Σ_{g: max g ≥ t} x_g ≥ r_t — the rank-1 Chvátal–Gomory cuts of the scaled
suffix cover rows. Their duals σ enter pricing only through ν_{max g}, so pricing is unchanged. LP+V dominates
the volume LB (the volume LB is the dual point π = 0, σ = (L+1,1,…)). The pure LP does **not**: it only sees
Σ S_t/W without ceilings.

| instance | volume | LP | **LP+V (certified)** | R7 (inherited) | UB |
|---|---:|---:|---:|---:|---:|
| sample 100 (not the canonical prefix) | 932 | 928 | **939** | 941 | 941 (optimum) |
| canonical 1k prefix | 115,091 | 115,118 | **115,200** | 115,237 (POC: 115,251) | 115,545 (POC, not re-verified) |

All are standalone, prefix-only, exact-checker-verified LBs (pending A2). 10k: not run (§3).

## 3. Scaling assessment (Q3; E-A3-2)

- Pricing is not the bottleneck: one exact pass over all ~2^n columns costs ≈1 CPU-s at n = 300k (numpy float
  or pure-Python integer); in C it would be ~30 ms.
- The restricted master is: column generation at 1k needed 82 iterations, ~46 columns per row, 76–197 CPU-s
  without stabilisation. Directly at 300k (300k–600k rows, ~10^7 columns) this is out of reach.
- Plain Polyak subgradient with exact pricing does **not** work: from the volume point (where every
  rc*_m = 0, a degenerate kink) it made zero progress on 1k in 60 CPU-s, two step rules.
- Windowed decomposition is sound for free: by §1, π/σ from independent windows can be concatenated and
  globally certified in ~1 s; violations from crossing columns are charged by the min(0, rc*) term. For
  quality, windows must be solved sequentially with the true global costs L+1+m and the carried-in ν from
  earlier windows (otherwise ν accumulates σ from previous windows and makes every later column negative).
  Cost estimate with the present code: 300 windows × 76–197 s ≈ 6–16 CPU-h; stabilised CG perhaps 5–10× less.
- **Recommendation: do not fund a full-scale LP or LP+V run.** On every tested prefix LP+V is below R7
  (gain over volume 109 vs 146 on 1k), so a full LP+V certificate would almost certainly land between the
  volume LB and R7. It is only worth scaling inside the hybrid of §5.

## 4. Why the LP is weaker than R7 (Q4)

Write F − volume = (L+1)x_0 + Σ_{t≥1} x_t with integer suffix excess x_t = B_t − r_t, and let spill_t be the
capacity that groups with max ≥ t spend on items < t. Feasibility gives W·B_t ≥ S_t + spill_t, i.e.
x_t ≥ (spill_t − ρ_t)/W with slack ρ_t = W r_t − S_t ∈ [0, W).
- **R7** keeps x_t (levels 0..H−1) as an integer DP state and tracks residual capacity per size class
  exactly (reservation slots, twos), so once spill exceeds ρ_t it pays a **whole** unit at every such t.
  It relaxes item identity (pooling/aggregation), not excess integrality.
- **LP+V** is the opposite: item identity is exact (columns are real groups), but B_t is fractional. It pays
  only (spill_t − ρ_t)/W at t, mixing groups so that spill is spread thinly across suffixes, and the
  "≤ one group per maximum" structure is convexified. On this instance the volume bound is already almost
  tight, sizes are small (mostly 2 and multiples of 5) and the residual gap is made of unit excess steps,
  so the convexification of excess loses most of what R7 recovers. (Mechanism: conjecture, consistent with
  both instances; not isolated experimentally.)
- For a single t with continuous spill, {B ∈ ℤ, W B ≥ S + spill, spill ≥ 0} has convex hull
  {B ≥ r_t, W B ≥ S + spill}: no MIR gain. The integrality gain is in the nested coupling of spills across
  many t, which is a path structure that a DP handles exactly and a polyhedral cut family does not cheaply.

Cheap strengthenings, paper assessment:
- **Subset-row (rank-1, 3-row, ½-multiplier) cuts** target odd packing conflicts (three items pairwise
  compatible, not jointly). Pricing gets one extra bit of state per active cut over its index span: fine for a
  few hundred local cuts at 1k, unclear at 300k. They do not address the suffix-excess loss above, and with
  mean size 22.7 such conflicts need items > 33 and are rare. Expect a small fraction of the 37–51-unit 1k gap to R7.
- Stronger per-suffix right-hand sides (bin-packing numbers, DFFs) instead of ⌈S_t/W⌉: G1 shows these add 0
  per suffix on this data. Not recommended.
- Rank-1 CG cuts combining several suffix rows with cover rows could capture some excess integrality but
  make pricing non-additive in general. Not recommended before the hybrid below.

## 5. New hypothesis H4 — Lagrangian hybrid of LP pricing and the reservation DP

From the proof in §1, the term Σσ_t B_t(P) need not be bounded by Σσ_t r_t. Any valid lower bound on
min_P Σ_t σ_t B_t(P) will do:

  F(P) ≥ Σπ + Σ_m min(0, rc*_m(π, σ)) + DP_σ,   DP_σ ≤ min_P Σ_t σ_t B_t(P).

With σ = (L+1, 1, …, 1) and π = 0, all rc*_m = 0 and DP_σ is exactly the R7 quantity: **the hybrid
contains R7 as a special case and LP+V as another** (DP_σ replaced by Σσ r). It is concave in (π, σ) if DP_σ
is a min over relaxed paths of costs linear in σ, so it is at least as strong as both and can be optimised by a
bundle method. Concretely, testing it at (π_LP, σ_LP) from the 1k LP+V certificate needs only R7 run with
per-position weights σ_t (725 of 1,000 are 0, others mostly 1–4): if DP_{σ_LP} − Σσ_LP r_t > 37.98 (LP+V value 115,199.02), the hybrid
beats R7 on 1k at that single point.
**Required before any claim:** a proof (A1) that R7's witness-preservation argument holds with arbitrary
nonnegative per-position weights instead of (L+1, 1, …, 1) (the "charge C ≤ actual e" step becomes
σ_t C ≤ σ_t e; trimming compares scalar history costs). Evidence level: conjecture.

## 6. Notes for the Lead
- `validation/check.py` documents `--prefix N` / `--offset A` but does not implement them (it checks only the
  full data file). Prefix plans currently need a derived data file.
- 1k UB 115,545 is POC best fit; not re-produced here.
- `data/sample_data.json` added with provenance (santai `data/` @ 7faa387, sha256 `0ab8c11f…bd92c`).
