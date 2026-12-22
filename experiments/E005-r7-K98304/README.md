# E005 — R7 full bound at K=98,304 (D10)

- Same sources/script as E003/E004 (`tools/r7/`, verbatim santai@7faa387). `CPUS=1 MEM=1536m WALL=21600`.
- **Result:** levels 10,245,621,297 (11,599.6 CPU-s, 341 MB); audit 10,245,621,297 (19,198.2 CPU-s, 312 MB). Agree.
- Gain over K=32768: **+75** (predicted ≈520). Gap to UB 10,245,623,436: **2,139** (≈0.21 ppm).
- K=98,304 is within the code guard (≤100,000); proof valid for all K (G1, D7). Not machine-proved.
- Interpretation: trim (pooling) loss is nearly exhausted on full data; remaining gap is structural R7 loss and/or UB slack (F17). Larger K not worthwhile.
- CPU: 513 min total under D10.
