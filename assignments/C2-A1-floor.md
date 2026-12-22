# Cycle 2 · A1b — Split the remaining gap: relaxation loss vs real UB slack (route R2)  (Opus, agent a298963f)

Branch `a1b-floor` from main (commit given in prompt). Budget: **≤ 60 CPU-min** container compute, each run ≤ 2 CPU, MEM=2g.

Context: accepted LB 10,245,620,055 (R7 K=8192), UB 10,245,623,436 (A2b), gap 3,381; E004 (K=32768) running.
1. Your R2: on suffix windows [n−m, n) (m from 500 to 2000, and a few interior offset-preserving windows if you can
   state the objective correctly), compute exact partial optima (no trim, large H, merges disabled or provably
   harmless) and compare with the UB's partial excess and with R7 at K=8192/32768. Classify each window's gap as
   relaxation loss vs UB slack. If a better suffix plan exists, attempt the splice and validate it with `validation/check.py`.
2. Using these exact floors, give an evidence-based estimate of how much of the 3,381 is UB slack vs LB loss, and
   whether larger K (beyond the code guard of 100,000, which would need a reviewed type widening per G1) is the best
   use of LB compute or whether a cost-to-go-ranked trim is worth prototyping. If you prototype a trim change, it must
   pass `tools/oracle/` exact tests (F10 hazard) and beat 4× K at equal CPU on windows before any full run.
