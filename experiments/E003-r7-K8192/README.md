# E003 — R7 full bound at K=8192 (H6 test)

- **Hypothesis (H6, A1):** most of R7's gap is trim loss; full K=8192 gains ≈2,700 (falsified if < 1,000).
- **Source:** `tools/r7/levels.cpp` (5a152283…f480), `tools/r7/audit.cpp` (e7a5cbf3…01ee), verbatim santai@7faa387. Script `tools/r7/run_full.sh`.
- **Command:** `CPUS=1 MEM=2g WALL=1800 compute/run.sh . OUT 'sh tools/r7/run_full.sh {levels|audit} 8192 4 4'`; data sha256 1cd1b759…778f, full 300k, standalone = global objective.
- **Resources:** levels 898.6 CPU-s (906 s wall, 46.8 MB RSS); audit 1,182.6 CPU-s (1,197 s wall, 42.5 MB). Total 34.7 CPU-min (owner approval D5).
- **Result:** both engines **10,245,620,055** (+2,598 over K=2048). Gap to UB 10,245,623,436 = **3,381**.
- **Verifier status:** two independent implementations agree; validity for all K ≥ 1 per G1 review (D7); K=8192 within code guard (≤100,000). LB ≤ UB holds.
- **Interpretation:** H6 supported (gain 2,598 vs prediction ≈2,700). Per-4×K gain ratio on full data ≈ 0.43 of gap.
- **Limitations:** same relaxation as K=2048, only the cap changes; not machine-proved.
