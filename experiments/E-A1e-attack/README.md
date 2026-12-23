# E-A1e · Adversarial tests of the A2e SPLIT relaxation (H9)

**Hypothesis under attack.** For every instance and every incumbent profile U (b ≥ 0),
A2e's reported `min(J_0+1, stored)` is ≤ OPT − F(U).
**Source.** 1598dfc. `research/A1e/code/road_attack.cpp` is `research/A2e/road.cpp` with ceiling constants as
macros, plus counters. Built by `research/A1e/code/build.sh` (= A2e `relax.sh` with `-DSPLIT -DPRESSURE`, no
`-DTAIL`).
**Harnesses.**
- `attack.py`: tiny instances, exact OPT from `tools/oracle/exact.py`.
- `attack2.py`: real data slices, exact OPT from `research/A1b/code/exact_window.cpp`. In this branch its future bound
  h now also carries the last-index weight; it still passes its 1,562 + 372 exact tests.
- `control.py`: v14 vs UB slices.

**Results.** 51,802 evaluations with 0 violations: batch 1 12,196; batch 2 38,625; batch 3 981. Real-scale controls
are in `controls.txt` (22 completed runs, all sound; 7 runs killed for memory are listed or noted as `rc=-9`). Details
are in `research/A1e/review.md`.
**Resources.** Container CPU ≈ 75 CPU-min. Batches 1–2 were not individually metered; their total is estimated from
wall time at about 15 CPU-min. Batch 3 ≈ 15. Memory-killed control attempts ≈ 40. Successful controls ≈ 3. Plus builds
and tests.
**Limitations.** Instances are tiny (≤ 12 items) or real slices (≤ 50 items exact; about 2k items for the controls).
The full 300k run was not replayed here.
