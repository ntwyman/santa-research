# E006 — R7 at H=C=5 (A1d replay on unmodified engines)

- Sources `tools/r7/{levels,audit}.cpp` (verbatim santai@7faa387); `CPUS=1 MEM=1536m`; full 300k data.
- **K=32768, H=C=5:** levels 10,245,621,857 (6,430.5 CPU-s); audit 10,245,621,857 (9,787.6 CPU-s). Agree, and match A1d's instrumented engine exactly.
- K=98,304 H=C=5 runs (both engines) were stopped by the lead at ~01:40 UTC after the optimum was certified (D15); no result.
- Valid for all K with 3 ≤ H ≤ 5, C ≤ H per G1. Best R7-family bound: 10,245,621,857; relaxation gap to certified OPT 10,245,623,436 = **1,579**.
- Consistency: LB ≤ OPT holds.
