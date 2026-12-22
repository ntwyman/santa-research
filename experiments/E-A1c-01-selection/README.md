# E-A1c-01 · Trim selection rules versus cost ranking (H7)

**Hypothesis.** Some cheap selection rule beats cost ranking at fixed K by enough to match 4×K at equal CPU.
**Source.** 21ec4bf plus `research/A1c/code/levels_sel.cpp` (sha256 5eded306…8fc3). Its transitions and pooling are
identical to `tools/r7/levels.cpp`; only the selection differs, via `R7_SEL` (0–5) and `R7_LAMBDA`.
**Data and objective.** Canonical data. Suffix-partial objective `Σ_{t≥a} x_t` on the last 2k (a=298000) and last 10k
(a=290000) items. `full.txt` sha256 c9e5de11…02af9.
**Validity.** `tools/oracle/check.py` at K=1, 2, 4, 16 for every rule: no overestimate, 600 cases each. G2's CE1 and CE2
were also run through rules 0, 3 and 5.
**Command.** `MEM=2g compute/run.sh /tmp/a1c OUT 'python3 /work/drive.py SEL[:LAMBDA],K,STOP,PERIOD …'`. Two jobs run
concurrently in a 2-CPU container. Deterministic.
**Resources.** Container child CPU: oracle runs ≈ 30 s; window batches 115.5 s and 78.6 s. Total **≈ 4 CPU-min**.
**Results.** See `research/A1c/README.md`. Fixed-K changes range from −21 to +1. Nothing approaches 4×K. Outputs are in
`out/` (SHA256SUMS); the last `P` line of each file is `i LB trims kept cuts states`.
**Interpretation.** Clean negative for cheap selection rules.
