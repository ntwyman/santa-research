# A2 — Adversarial exact oracle / certificate review  (Codex GPT-6.3-Astra)

Branch `a2-adversarial`. Budget: ≤ 10 CPU-min container compute.

Goal: an exact oracle written independently from the specification, and discriminating adversarial tests of the inherited Round 7 bound (and, later, of new candidate bounds from other specialists).

Deliverables (in `research/A2/` and `tools/oracle/`):
1. An exact small-instance solver written from `start_here.md` §2 only (do not read or port santai `solvers/exact_small.py` or santa's oracle until yours is done; afterwards cross-check against them). Supports arbitrary W, L ≥ 0, zero sizes, nonstandard sizes. Second independent method where cheap (e.g. subset DP + brute-force set-partition enumeration for n ≤ 8).
2. An adversarial generator + harness that runs any bound program (stdin `n c_0..c_{n-1}` → integer, matching santai `levels.cpp`/`audit.cpp` CLI `K H C`) and fails closed on bound > opt. Include: repeated sizes, residue-5 boundaries, many twos, forced pooling at small K (K=1,2,4; check the `R7_POOL=1` stderr marker that pooling actually happened), high excess (heavy >50 items), competing history costs, cross-boundary assignments, intentionally inflated bound (must fail).
3. Run Round 7 (`santai/solvers/experiments/math/r7/levels.cpp` and `lead/r6/audit.cpp`, pinned) over the suite. Note: the R7 proof is stated only for the canonical alphabet (2 or multiples of 5 ≤ 100, W=100, L=3) — test outside it only to map the boundary, and label such failures as "outside stated assumptions", not refutations.
4. `research/A2/report.md`: oracle design, cross-checks, coverage (how many instances exercised pool/merge/aggregate-exit paths), any refutation with minimal counterexample, residual concerns. Also list which adversarial families you consider most likely to break a pooling-based bound and why.

Later in the cycle the Lead may send you a candidate certificate (e.g. an LP dual certificate checker) to try to break.
