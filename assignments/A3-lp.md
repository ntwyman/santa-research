# A3 — Alternative exact formulation: set-partitioning LP and dual certificates  (Claude Opus 5.5)

Branch `a3-lp`. Budget: ≤ 10 CPU-min container compute (image has HiGHS `highspy`, OR-Tools, numpy).

Hypothesis H1. Columns = feasible groups g (Σc ≤ W), cost L+1+max(g). LP: min Σ cost_g x_g s.t. each index covered once, x ≥ 0. Any π with reduced cost cost_g − Σ_{i∈g} π_i ≥ 0 for ALL feasible g gives LB = Σ π_i (weak duality; covering-with-equality, π free). Pricing over all columns is exact and cheap: for each m, min over g with max(g)=m of reduced cost = (L+1+m) − π_m − KS_m(W − c_m), where KS_m(w) = max π-weight subset of {0..m−1} with total size ≤ w (take only π_i>0). Updating KS incrementally over m costs O(W) per item → O(nW) per full pricing pass.

Questions, in order:
1. On canonical prefixes 100 / 1,000 / (10,000 if tractable), what is the LP optimum vs volume LB, vs R7 (941 / 115,237 / 11,271,241; POC wider DP gave 115,251 on 1k), vs best known UB (941 sample optimum; 1k UB 115,545 — verify by producing/validating a plan if possible)? Note the 100-item sample is `santai/data/sample_data.json`; check whether it equals the canonical 100-prefix and label accordingly. Use column generation with the exact pricing; stop on reduced cost ≥ 0 over all columns.
2. Certificate: produce π as exact rationals/integers (scale, round down, then repair to exact dual feasibility — e.g. subtract max violation share, or verify with exact pricing and lower π where violated) and write a small independent checker `tools/lpcert/check_dual.py` that recomputes exact pricing over all columns and returns Σπ (floor if fractional) only if dual feasible. The checker must not share code with the solver.
3. Scaling: can the full 300k LP be solved or approximately dual-solved (e.g. by subgradient/bundle on Lagrangian with exact pricing, or by windowed decomposition whose duals combine into one globally feasible π)? Give a reasoned assessment with measured per-pass costs; do not attempt a long full run this cycle.
4. If LP ≤ R7 on prefixes, say so plainly (negative result) and characterise why (what the LP cannot see that the reservation DP does); consider cheap strengthenings (e.g. subset-row / rank-1 cuts on twos) only as a paper assessment.

Deliverables: `research/A3/README.md`, code under `tools/lp/` and `tools/lpcert/`, experiment records. Your certificate checker will be independently attacked by A2.
