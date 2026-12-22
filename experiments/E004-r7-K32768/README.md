# E004 — R7 full bound at K=32768

- Same sources/script as E003 (`tools/r7/`, verbatim santai@7faa387). `CPUS=1 MEM=2g WALL=7000`.
- **Result:** levels 10,245,621,222 (3,695.5 CPU-s, 168 MB RSS); audit 10,245,621,222 (6,193.3 CPU-s, 151 MB). Agree.
- Gain over K=8192: +1,167 (ratio 0.449 of previous gain). Gap to UB 10,245,623,436: **2,214**.
- Verifier status: two independent implementations agree; proof valid for all K (G1, D7). Not machine-proved.
- CPU 164.8 min under D5.
