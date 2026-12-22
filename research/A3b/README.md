# A3b — H5 hybrid (LP pricing + weighted R7) cheap test

- Weighted R7 engine `tools/hybrid/wlevels.cpp` (charge accounting only; diff vs verbatim original
  `levels_orig.cpp`). Reproduces 941 / 115,237 at σ = (4,1,…,1); 0 violations in 18,000 weighted oracle
  comparisons.
- Hybrid checker `tools/lpcert/check_hybrid.py` (exact pricing + engine call, strict mode).
- Result (E-A3b-1): **negative.** At the LP point the DP gain is exactly 0 (sample 939, 1k 115,200); on the
  segment to R7 the hybrid is maximised at the R7 end (941 / 115,237). No gain over R7.
- Proof obligations for Claim W: `proof-obligations.md` (open, not proved by the author).
