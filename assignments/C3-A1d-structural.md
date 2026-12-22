# Cycle 3 · A1d — Where is the remaining LB loss? (structural R7 relaxations)  (Opus, agent a298963f)

Branch `a1d-structural` from main (commit in prompt). Overnight CPU is pre-authorized (D12): up to **8 CPU-hours**,
≤ 4 concurrent containers (each 1–2 CPU, MEM ≤ 1.5g; Docker VM has 10 CPU / 8 GB and E005's replay uses 1 CPU until ~22:10 UTC).
Commit progress after every result (usage limits may pause you).

Facts: R7 K=2048/8192/32768/98304 = …617,457 / …620,055 / …621,222 / …621,297 (98,304 replay pending). Trim loss is
nearly exhausted (+75 for 3× K). UB 10,245,623,436 → gap ≈ 2,139. UB locally optimal on 1k/2k windows (F13, F16).
On suffix windows ≤2k, R7 K=32768 = exact floor (F14).

Questions:
1. **Where** does the remaining gap accrue? Run your instrumented partial engine (E-A1-01) at K=32768 (or 98,304) on the full
   data and compare with the UB's partial excess at checkpoints: profile G(a) per 10k block. Uniform vs concentrated?
2. **Which relaxation** is responsible? Holding K large (≥ 32768), test one change at a time on full data and/or long suffix windows:
   (a) H=C=5 (allowed by the code; G1); (b) more slots than ten — widen the key (16 × 7-bit slots + credit fit in 128 bits)
   in a copy, changing only the slot count; (c) any other relaxation you identify (e.g. 5-lb vs 10-lb reservation choice).
   Each modified engine must pass `tools/oracle/` exact tests (F10) before a full run. Report Δbound per change.
3. If a change gains materially, state precisely what code changed and what proof obligation is new, for independent review
   (the lead will route it to G-review). Do not mark it proved yourself.
End with the COMMON.md report format, including CPU used.
