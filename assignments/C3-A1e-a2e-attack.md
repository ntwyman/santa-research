# A1e — Independent review and adversarial testing of the A2e optimality claim  (Opus, agent a298963f)

Budget ≤ 2 CPU-hours (D12). Claim H9 (see BLACKBOARD): `research/A2e/proof.md` + implementation in `research/A2e/`
show every plan costs ≥ F(U) for U = `data/ub_a2b.json`, i.e. U is optimal. A Gemini reviewer (G3) checks the proof
independently in parallel; do not read `research/G3/`.

1. **Adversarial tests (priority).** The decisive property: for ANY instance and ANY feasible incumbent U (especially
   suboptimal ones), the reported bound F(U) + min(C_0+1, min final price) must be ≤ OPT. Build a harness that runs the
   A2e engine in its global-relaxation mode (the split/two-ceiling configuration with the same flags as the full run,
   but with small K, small A, forced cutoffs/merges) on tiny canonical-alphabet instances from `tools/oracle/` with
   (a) the optimal plan, (b) deliberately suboptimal feasible plans (one extra group; a worse leader; split twos),
   (c) plans whose profile b_i has high excess. Any case with reported bound > OPT refutes the method. Also test that the
   engine never certifies 0 when OPT < F(U). Report coverage: how many seeds/returns/class changes/cutoffs/merges fired.
2. **Proof review** from the claim text, focusing on the last-return argument with adaptive and rising ceilings and the
   pruning-by-future-peak test (is every pruned path covered by some later last-return seed?).
3. Verdict + minimal counterexample if any. Branch `a1e-attack` from main (commit in prompt). Commit often.
