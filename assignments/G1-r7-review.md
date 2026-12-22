# G1 — Independent proof review of the Round 7 reservation lower bound  (Antigravity / Gemini)

Third model family; you were not involved in authoring or auditing. Budget: model time ~60 min; ≤ 3 CPU-min container compute
(only small checks). Credits are limited: be efficient, don't run broad experiments.

Claim under review (H0): for the canonical alphabet (sizes 2 or positive multiples of 5, ≤ 100), W = 100, L = 3, the
santai Round 7 calculator `levels.cpp` returns, for **every cap K ≥ 1** and H = C = 4, a lower bound on the optimum
of the problem in `start_here.md` §2. (Full data at K=2048 gives 10,245,617,457; we may run larger K, so validity must
not depend on K.)

Sources (read-only, pinned santai @ 7faa387 at `~/agents/santa-research-refs/santai`):
`research/lower_bounds.md`, `research/lead/r5/reservations.md`, `research/lead/round6.md`, `research/math/force.md`,
`research/math/r7/README.md`, code `solvers/experiments/math/r7/levels.cpp`.

Procedure (order matters for independence):
1. From the spec and those sources ONLY, write `research/G1/review.md` part 1: for each step (reservation exchange,
   slack/residue equation, exact-fill exchange, ten-slot merge, trim + pooled slot construction, aggregate e ≥ H
   entry/stay/exit with charge C, index-0 multiplier, final addition of the volume LB), give your verdict
   (sound / gap / unclear) with the precise reason. Focus hardest on: (a) pooling — a pooled state combines the minimum
   cost and minimum waste from different discarded histories; does each later transition still dominate every real
   witness? (b) the aggregate — is every real exit from e ≥ H to H−1 representable, and is the charge never above the
   actual excess, including a witness at excess H−1 after a rise; (c) whether anything relies on K (trim ranking by cost)
   or on nth_element tie-breaking for validity rather than strength; (d) the code matching the text (integer
   division, key packing widths, overflow).
2. Only after committing part 1, read `research/A1/r7-audit.md` (another reviewer's consolidated invariant) and
   `research/A3b/proof-obligations.md`. In part 2, say whether their invariant is correct and complete, and list
   any disagreement with your part 1.
3. Final verdict: ACCEPT (sound for all K), ACCEPT-WITH-CONDITIONS, or REJECT, with a minimal counterexample or a precise
   gap if rejecting. Small exact checks may use `tools/oracle/` in the container via `compute/run.sh`.

Work on branch `g1-review` in your worktree; commit; do not push; do not modify other files.
