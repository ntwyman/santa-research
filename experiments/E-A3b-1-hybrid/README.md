# E-A3b-1 — Hybrid bound (H5) at the LP point and on the R7–LP segment

**Hypothesis (H5).** F ≥ Σπ + Σ_m min(0, rc*_m(π,σ)) + DP_σ with DP_σ = weighted R7. Cheap test: at
(π_LP, σ_LP) from the LP+V certificates, does DP_σ − Σσ_t r_t exceed 37.98 on 1k (beat R7 115,237) / 2.10 on
the sample (beat 941)?

**Source revision.** branch `a3b-hybrid` (from main `35ec51e`); `tools/hybrid/wlevels.cpp` sha256
`5cf727535ad92e91e930187045ed8af7a6de02d620be858a02b1679570b322ee` (binary `15832710…b812`, clang 14.0.6 -O3 in
image `santa-research-compute:1`); original `levels_orig.cpp` sha256 `5a152283…5f480` (binary `c88ce74a…08dc`);
`tools/lpcert/check_hybrid.py`, `tools/hybrid/{wexact,wcheck,mix}.py`, `tools/hybrid/run_all.sh`.
LP certificates: `experiments/E-A3-1-lp-prefixes/certs/{s100c,p1kc}.cert.json` (sha256 `fa72ce96…`, `cb0a0cae…`).

**Datasets / objective.** `data/sample_data.json` (not the canonical prefix) and canonical 1k prefix; standalone
F (W=100, L=3); prefix-only. Engine parameters K=2048, H=4, C=4 (R7 production setting).

**Commands.** `compute/run.sh . OUT 'sh tools/hybrid/run_all.sh repro|oracle|hybrid'`.
Mixtures θ = p/10, p = 0..10: π' = pπ, σ' = (10−p)·D·σ_R7 + pσ_LP, D' = 10D; exactly dual feasible for every θ
(rc' = θ·rc_LP ≥ 0). Every value is checked by `check_hybrid.py --strict` (exact pricing + engine run).

## Results
Reproduction (σ = (4,1,…,1)): original, weighted-default, weighted-explicit-unit all give **941 / 115,237**;
the hybrid checker with π = 0 returns hybrid_lb 941 / 115,237 (dp_gain 9 / 146 over volume).

Weighted oracle: 18,000 comparisons, **0 violations** (details in `research/A3b/proof-obligations.md`).
Tight fraction e.g. K=2048: unit 587/600, sparse 591/600.

Hybrid along the segment (θ = 0 is R7, θ = 1 is the LP+V point), all `dual_feasible: true`:

| θ | sample: DP gain | sample hybrid (exact → LB) | 1k: DP gain | 1k hybrid (float → LB) |
|---:|---:|---|---:|---|
| 0.0 | 9.0 | 941.000 → **941** | 146.000 | 115,237.000 → **115,237** |
| 0.1 | 8.1 | 940.790 → 941 | 132.286 | 115,234.088 → 115,235 |
| 0.2 | 7.2 | 940.579 → 941 | 118.596 | 115,231.200 → 115,232 |
| 0.3 | 6.3 | 940.369 → 941 | 104.419 | 115,227.825 → 115,228 |
| 0.5 | 4.5 | 939.948 → 940 | 76.131 | 115,221.141 → 115,222 |
| 0.7 | 2.7 | 939.528 → 940 | 46.552 | 115,213.166 → 115,214 |
| 0.9 | 0.9 | 939.107 → 940 | 16.100 | 115,204.318 → 115,205 |
| **1.0 (LP point)** | **0 (exact)** | 938.897 → 939 | **0 (exact)** | 115,199.020 → 115,200 |
All 22 rows with certificate sha256 and exact rational hybrid values: `mixture_cert_hashes.txt` (rows in θ order 0..1). Certificates are regenerable with `mix.py` and not committed.

**Verdict: clean negative for the specified test.** At (π_LP, σ_LP) the weighted DP gains exactly 0 over Σσ r on
both instances, so the hybrid equals LP+V (939 / 115,200). Along the segment it is concave (e.g. 1k θ = 0.5:
115,221.14 vs linear 115,218.01) but monotone decreasing from R7; it never exceeds R7. Evidence level:
conditional on Claim W (unproved), prefix-only, verified arithmetic.

**Interpretation.** By complementary slackness σ_LP,t > 0 only where the LP+V optimum has B_t = r_t. The weighted
DP can also reach zero excess at all those positions at once and put all its integer excess where σ_LP = 0, so
it adds nothing there. The excess integrality R7 enforces is located where the LP pays through item prices π,
not through σ. The segment direction from R7 has slope ≈ −29 per unit θ on 1k (−2.1 on the sample). This does
not show that R7 maximises the hybrid over all (π, σ): other directions are untested (a supergradient ascent
would need the DP's argmin B-profile, which the engine does not output).

**Resources.** repro ≈ 4 CPU-s (×2), oracle ≈ 42 CPU-s (×2: pre- and post-headroom-fix revisions, identical
results), hybrid sweep ≈ 10 CPU-s (×2, first attempt stopped at the old 2^32 per-weight cap). Total ≈ 115 CPU-s.

**Limitations.** One direction in (π, σ) space; two instances; K=2048,H=C=4 only for the hybrid; engine
tie-breaking under `nth_element` is library-dependent (affects value, not validity).
