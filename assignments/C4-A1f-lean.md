# Cycle 4 · A1f — Lean 4 formalisation of the optimality certificate's soundness  (Opus, agent a298963f)

Branch `a1f-lean` from main (commit in prompt). Lean 4 + Mathlib are prebuilt at `~/src/mil` (toolchain
`leanprover/lean4:v4.34.0`, `.lake` 8 GB). Create a Lake project under `formal/` in your worktree that depends on that
Mathlib build (path dependency or copy of the manifest — do NOT re-download/re-build Mathlib; if impossible, stop and report).
Lean checking may run on the host (it is a proof checker, not solver code). Budget: ≤ 1 CPU-h of build time.

Goal, in stages — commit after each; a sorry-free stage is a deliverable, partial stages are fine:
1. **Problem + identity.** Define ordered instances (sizes c : Fin n → ℕ, W, L), feasible partitions (as a group-label
   function or a Finset partition — your choice, justify), the cost F, the suffix counts B_t, and prove
   F(P) = L·B_0 + Σ_t B_t and B_t ≥ ⌈S_t/W⌉. Sorry-free.
2. **Abstract last-return theorem.** Formalise the core of `research/A2e/certificate.md` on an abstract labelled
   transition system: real paths with per-step charges, a relaxed system whose states dominate real states
   (price ≤, capacity ≥, closed under the allowed moves), pruning by ceilings C_i (allow C_i ≤ C_{i+1}+1 rises) with a
   monotone lower estimate h of future peaks, and return seeds. Prove: if the relaxed computation's final value is ≥ 0
   then every real path's total charge is ≥ 0. State every hypothesis explicitly; these hypotheses are exactly what the
   implementation must satisfy.
3. **Instantiate** as far as feasible for the canonical problem: reservation conversion lemma (twos → 5/10 reservations
   without increasing any B_t), slack identity, exact-fill exchange, single-room seed dominance. Leave clearly marked
   `sorry`s only where you run out of budget, and list them.
Deliver `formal/README.md`: what is proved sorry-free, what is assumed, and the precise gap between the Lean theorem and
the C++ run (implementation trust is covered separately by an independent reimplementation). No `axiom`s beyond Lean/Mathlib's.
