# Graveyard — failed or superseded approaches

Inherited negative results (evidence in predecessor repos, see PROVENANCE.md). Revisit only with a new mechanism.

| ID | Approach | Failure mechanism | Scope tested | Revisit if |
|---|---|---|---|---|
| G1 | Per-suffix integrality (DFFs, coal rule) on volume LB | Adds 0 on the real list: loss is from trip coupling, not per-suffix rounding | santa ticket 01 | Never alone |
| G2 | Primal neighbourhoods: windows ≤28, straddle_lns 36, beam_lns on 200 blocks, pair descent, CP-SAT, crossover | v14 is +2 min over Round 5; further passes add 0 | santa tickets → v14 | A mechanism derived from LB witnesses/excess profile, not a bigger neighbourhood |
| G3 | Independent physical residual envelope (rank maxima) | Admits incompatible placements; cap 56/128 trailed R7 cap 512 by 59/196/477 on 1k/4k/10k | santai r11 README | Union of incomparable envelopes at identified cuts |
| G4 | Increasing R7 threshold to 5 / cap without changing trim | No gain on canonical prefixes; trimming changes, not monotone | santai r7 | Paired with a pooling change |
| G5 | Local block optimality as global evidence | 52 slices / 21 blocks locally optimal ≠ global; no-crossing in incumbent ≠ none in other plans | v14 handoff | — |
| G6 | Set-partitioning LP (and LP + suffix-count cuts) as global LB (H1) | Weaker than R7 on sample (928/939 vs 941) and 1k (115,118/115,200 vs 115,237). LP keeps item identity but lets suffix excess be fractional; plain subgradient from volume point degenerate (all rc=0), gained 0 in 60 CPU-s | A3, research/A3 @ d997ee6 | As a component of the H5 hybrid only |
| G7 | H5 Lagrangian hybrid Σπ + Σmin(0,rc*) + weighted-R7 DP_σ, tested at LP point and on R7→LP segment | 0 gain at LP point; concave along segment, maximum at the R7 endpoint (1k). σ_LP is supported where LP excess is 0, so the integral DP evades it | A3b @ fa45211, 1k + sample, ~2 CPU-min | Engine exports path profile B_t so a bundle ascent from the R7 point can be run cheaply AND a reason exists to expect ascent directions (e.g. π penalties on twos) |
| G8 | Smarter R7 trims at fixed K: Pareto (cost,waste) pools; dominance-filtered pools; graded top-k coarsening | +0/+3, +0, +1 (2× CPU) on last 2k/10k suffix windows at K=2048; history-mixing is frequent (60,134 trims) but not where loss is | A1 E-A1-01 | A cost-to-go-ranked trim beating 4×K at equal CPU on windows |
| G9 | Summing per-interval (block) bounds (H3) | Theorem (A1 R3): ≤ global DP pooled at same boundaries; cannot be stronger | A1 routes.md R3 | Never as a bound; only as parallel replay format |
| G10 | ~~Cost-to-go-ranked R7 trim proven useless~~ **RETRACTED** | F15 refuted by G2: alternative selections can strictly beat cost ranking (multi-trim and credit-class effects) | research/G2/review.md | Now open as H7 |
| G11 | H7 cheap state-selection rules at R7 trim (fill budget, per-credit quotas, 1–2 step lookahead, slot-count penalty) | ≤ +1 at fixed K; 4×K wins by 13–112 at equal CPU on last 2k/10k; cheapest path still escapes to pool priced near cut (G2 §4.1) | A1c @ 4111866, ~4 CPU-min | A cheap, valid slot-dependent cost-to-go estimate |
