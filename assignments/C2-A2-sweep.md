# Cycle 2 · A2c — Whole-road exact window sweep for UB (own diagnostics)  (Codex, agent 127ad075)

Branch `a2c-sweep` from main (commit given in prompt). Budget: **≤ 150 CPU-min** container compute. You may run up to
2 containers concurrently (each ≤ 2 CPU, MEM=2g — two R7 runs are also using the Docker VM). Per-run wall may exceed
5 min only if you checkpoint results; prefer many short runs.

Goal: improve the accepted UB `data/ub_a2b.json` (10,245,623,436) using windows chosen by **our own diagnostics only**.
Do not use E002 locations beyond those already used, and never open `/Users/nick/*.json`.

1. Build a cheap, own-diagnostic ranking of windows over the whole road. Candidates: v14/UB residual profile
   (slack of groups by leader), local excess x_t of the UB, R7 partial-gap growth per block (A1 `research/A1/code`,
   E-A1-01 profile), or simply a systematic stride. Justify briefly. Calibrate on the six known windows (does the ranking
   find them?), reported honestly.
2. Sweep with your A2b exact window method (consider D/E limits; A2b found E=2 too tight). Record each window
   (interval, groups, items, D, E, old/new charge, CPU) in a machine-readable table, including zero-gain windows —
   that table is the evidence for where the UB is locally optimal.
3. Apply non-overlapping improvements to the UB, validate the full plan with `validation/check.py`, and commit
   candidates. Report the measured rate of gain per CPU-min and an estimate of what a full sweep would cost/yield.
Stop when the budget is used or the marginal gain rate falls to ~0 over a representative sample.
