# Cycle 2 · A1c — H7: smarter state selection at trim  (Opus, agent a298963f)

Branch `a1c-selection` from main (commit in prompt). Budget **≤ 45 CPU-min** container compute, ≤ 2 CPU, MEM=2g per run.

Context: G2 (`research/G2/review.md`) refuted F15 with small counterexamples where keeping a non-cheapest set of states
gives a strictly higher final R7 bound. Every selection rule is valid (G1 §1.3(c)), so this is purely a strength question.
Your earlier pooling variants (G8) changed *how* discarded states pool, not *which* states are kept.

Question: is there a cheap selection rule that, at fixed K, beats cost ranking by enough to matter, ideally matching
4×K at equal or lower CPU?
1. Propose 2–3 rules with a mechanism (e.g. reserve part of the K budget per credit class r or per slot-signature to
   avoid pooling a bottleneck class as in G2's CE2; cost + cheap lookahead estimate as in CE1; keep states whose
   children will coalesce). Justify each from G2's mechanisms.
2. Implement them in a copy of `tools/r7/levels.cpp` changing only the selection, and run `tools/oracle/` exact tests
   (F10 hazard: invalid pruning can look like a gain).
3. Compare with cost ranking on your suffix windows (last 2k, last 10k) at K=2048 and 8192, against the exact floors and
   the 4×K baseline, at measured CPU. Report a clean negative if nothing beats 4×K at equal CPU.
No full-data runs. End with the COMMON.md report format.
