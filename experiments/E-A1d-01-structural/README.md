# E-A1d-01 · Structural relaxations of R7 at large K (H, slot count), gap profile, path trace

**Question.** Which R7 relaxation binds once trim loss is nearly exhausted (E005: +75 for 3× K)?
**Source.** dde2b97 plus `research/A1d/code/levels_x.cpp`. It is `tools/r7/levels.cpp` with NSLOT as a parameter, path
counters that never affect any decision, optional STOP/PERIOD output, and the H guard raised to ≤ 6. At NSLOT=10 it
matches the original output on the 100/1k/3k prefixes. Oracle: 600 cases × K ∈ {1,2,4,16} × H ∈ {4,5,6} ×
NSLOT ∈ {10,16}, with no overestimate.
**Data and objective.** Canonical data. Full objective, plus suffix-partial `Σ_{t≥a} x_t` at checkpoints every 1000.
UB `data/ub_a2b.json`. Profile computed by `research/A1d/code/profile.py`.
**Commands.** `CPUS=1 MEM=1500m WALL=… compute/run.sh /tmp/a1d OUT 'sh /work/one.sh TAG NSLOT K H STOP PERIOD'`
(full runs and the 30k window), and `win*.sh` (10k windows). The input `full.txt` (sha256 c9e5de11…02af9) is
`n` followed by the sizes. Deterministic.
**Resources** (child CPU-s): oracle and regression ≈ 200. 10k windows 1,242 + 505 + 812. Full H=4 K=32768 4,248.
Full 16-slot 4,203. Full H=5 K=32768 6,540. Stopped H=5 K=49152 ≈ 2,450 (no result). 30k window H=5 K=98304 1,875.
**Total ≈ 22,100 CPU-s ≈ 6.1 CPU-h** (D12 cap 8). Peak RSS 476 MB.
**Results.** Full H=C=5 K=32768 = **10,245,621,857** (+635; gap 1,579). Full 16 slots: +1. Full H=4 K=32768 reproduces
10,245,621,222. Cheapest-path events (pools/exits/merges): H=4 48/156/20; H=5 164/4/49. Windows and profile: see
`research/A1d/README.md`. Outputs are in `out/` (the `P` lines are `i minPartial pools exits merges trims states`;
`full_runs.log` and `window_runs.log` hold the resource lines).
**Verifier status.** Not yet replayed with the unmodified `tools/r7/levels.cpp 32768 5 5` (predicted 10245621857).
H=5 lies inside G1's accepted scope.
