# Cycle 2 · A2d — Neighbourhood scale and boundary test  (Codex, agent 127ad075)

Branch `a2d-scale` from main (commit in prompt). Budget: remaining **≤ 140 CPU-min**, ≤ 2 concurrent containers, MEM=2g.

A2c showed every fixed 1k window is locally optimal, but its own positive control shows boundaries matter, and A2b's
gains came from 1.4k windows. Question: does the UB stay locally optimal as the neighbourhood grows and boundaries move?
1. Half-shifted 1k grid (windows [1000j+500, 1000j+1500)) over the whole road, same limits. Cheap (~5 CPU-min).
2. Larger windows: 2k-index grid (and 4k if per-window cost allows), both aligned and half-shifted, at D/E limits that
   recover all six known v14 gains as positive controls (verify on v14 first). Measure CPU per window vs size.
3. Optional if budget remains: windows centred on the UB's largest excess cuts (your suggestion).
Apply any non-overlapping improvements, validate with `validation/check.py`, commit candidates. Record every window,
zero gains included. Report the gain rate per CPU-min at each scale. Stop when budget is used or two scales give 0.
