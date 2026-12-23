# Cycle 4 · A2g — Generality of the two-ceiling certificate  (Codex, agent 127ad075)

Branch `a2g-general` from main (commit in prompt). Budget ≤ 3 CPU-h container compute, ≤ 3 concurrent containers.

Question: is the method a general tool or a fit to one instance?
1. **Same alphabet, new instances.** Generate seeded random instances with the canonical size distribution (empirical
   frequencies of the canonical data; also i.i.d. and run-structured variants) at n = 1k, 10k, 100k (300k if cheap).
   For each, produce a strong incumbent by your own methods (exact windows etc.), then run the certificate. Report how
   often the gap closes to 0, the residual when not, and CPU/memory scaling. Compare with R7 (`tools/r7`, K=32768, H=C=5).
2. **Other parameters.** L ∈ {0, 1, 10}, and W = 100 vs other multiples of 5 if the code supports it. Map what the
   proof assumes (state it) and what breaks.
3. **General sizes.** Sketch (paper only, or a prototype if cheap) how the reservation step generalises beyond
   "2 or multiples of 5" — e.g. arbitrary integers via residue classes — and the expected state-space cost.
Every certificate claim on a new instance must be validated against `tools/oracle/` where n is small, and labelled
author-only otherwise. End with the COMMON.md report format.
