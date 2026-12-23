# Cycle 4 · A4 — Clean-room full-scale reimplementation of the optimality certificate  (new Claude Opus agent)

Branch `a4-cleanroom` from main (commit in prompt). Budget ≤ 2 CPU-h container compute (`compute/run.sh`, ≤ 2 CPU, MEM ≤ 4g).

Independence rules (strict): read `start_here.md` §2, `research/A2e/certificate.md`, and the data/plan files only.
Do NOT read any source in `research/A2e/` other than certificate.md and proof.md, nor `research/A2b/residual.h`,
`research/G3/`, `research/A1e/`. Write your own implementation from the certificate text, in C++17 or Rust, with your own
data structures.

1. Review certificate.md as a specification: list every point where it is ambiguous or where you had to make a choice
   (this is also the independent review of the new document). Ask nothing; decide, and record decisions.
2. Implement the bound calculation (incumbent-relative scan, two ceilings, return seeds, pruning, exact fill, dominance,
   cutoffs). Correctness tests: on tiny instances vs `tools/oracle/` exact optima with optimal and deliberately
   suboptimal incumbents (reported bound ≤ OPT always; reports < 0 when the incumbent is suboptimal and the search width allows).
3. Run on the full data with incumbent `data/ub_a2b.json`. Your parameters (K schedule, ceilings) may differ from A2's —
   any valid configuration that returns final difference 0 independently certifies optimality. Report the result,
   CPU, memory, states, and whether your run agrees with A2's aggregates where configurations coincide.
4. Also run with incumbent `data/santa_v14.json`: the bound must be ≤ −40 relative to v14 (it is 40 worse than optimal).
End with the COMMON.md report format.
