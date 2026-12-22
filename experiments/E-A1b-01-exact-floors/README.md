# E-A1b-01 · Exact suffix-partial floors, sandwiches and conditional exact windows

**Hypothesis.** The window gaps (UB partial − R7 partial) split into R7 relaxation loss and UB slack. Exact floors
decide which is which.

**Source.** Branch a1b-floor from d5a2bbc. `research/A1b/code/exact_window.cpp`
(sha256 e923c2ef…90a9; final version with the per-level beam). The m=1000/1500/2000 sandwich runs used the earlier
global-beam variant, preserved verbatim as `ew_global.cpp` (sha256 4147b70c…31). `research/A1/code/levels_partial.cpp`
(0ff47335…6b6f) is R7 with partial output. Helpers: `make_cond.py`, `partials.py`.

**Data and objective.** Canonical data (1cd1b759…778f) and UB `data/ub_a2b.json` (efd2339a…7ca4). Two objectives:
(a) the suffix-partial `Σ_{t≥a} u_t x_t`, original indices, u=1 for a>0; (b) the conditional objective: the true cost
`Σ(4+max)` of a freed set of UB groups, with all other groups frozen. Input `full.txt` is `n` followed by the sizes,
sha256 c9e5de11…02af9.

**Tests.** `test_exact_window.py`: 1,562 exact equalities with `tools/oracle/exact.py`, plus pruning tightness.
`test_conditional.py`: 372 brute-force equalities. 0 failures.

**Commands** (run from `/tmp/a1work`, which holds the .cpp files, `full.txt`, `cond_*.txt`/`ci_*.txt` from `make_cond.py`
and the drivers in this directory):
`MEM=2g compute/run.sh /tmp/a1work OUT 'python3 /work/ew_drive.py A,U,11'` (exact; set `B=<beam>` in the command for a
beam); `ewc_drive.py` / `par4.py` for conditional runs; `par.py` / `par3.py` for R7 K=32768 plus beam in parallel.
Deterministic, no seed.

**Results** (full table and interpretation in `research/A1b/README.md`):
- Exact floors E = 68 / 155 / 238 / 287 at a = 299500 / 299000 / 298500 / 298000. R7 equals E at K ≥ 32768; loss at
  K=8192 is 0/0/3/7.
- UB partial minus floor = 8/11/12/7: a boundary effect.
- Conditional exact equals UB value on the freed sets {leader ≥ 299500} (76) and {leader ∈ [A, A+500)} for
  A = 297500/297000/296500/296000 (59/89/75/89). All runs had 0 merges and 0 drops.
- Beam returned no plan within U on 4k and 10k windows. R7 window partials: 4k 546/566/574 and 10k 1350/1427/1470 at
  K = 2048/8192/32768 (`out/`, SHA256SUMS).

**Resources** (child CPU-s): oracle tests ≈ 13. Exact m=500 runs 62 + 92 + 59 (incl. an m=1000 run killed at 2 GB) and
conditional 90. Sandwich beams 285 + ~127 (killed at wall) + 107. 10k window 225. Per-level beam attempts killed at the
wall ≈ 300 + 280. 4k sandwich 178. Interior conditional 100 + 77. **Total ≈ 2,000 CPU-s ≈ 33–34 CPU-min.** Peak RSS
2.0 GB (killed run), otherwise ≤ 1.1 GB.

**Verifier status.** Exactness rests on the accepted R7 transition proof (G1) minus all relaxations, plus the oracle
tests. Not independently reviewed. No new plan, so `validation/check.py` was not applicable.

**Limitations.** See `research/A1b/README.md`.
