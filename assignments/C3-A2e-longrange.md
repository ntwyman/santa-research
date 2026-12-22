# Cycle 3 · A2e — Long-range UB improvement  (Codex, agent 127ad075)

Branch `a2e-longrange` from main (commit in prompt). Overnight CPU is pre-authorized (D12): up to **8 CPU-hours**,
≤ 3 concurrent containers (MEM ≤ 2g). Commit checkpoints often (Codex usage limits may pause you; resume from checkpoints).

Facts: the accepted UB `data/ub_a2b.json` (10,245,623,436) is conditionally locally optimal on every 1k and 2k leader window,
aligned and shifted (F13, F16). Gap to LB ≈ 2,139; it is not known whether any of it is UB slack.
Never open /Users/nick/*.json.

Question: is there any improvement requiring rearrangement beyond 2k-index windows or outside your D/E limits?
Pick mechanisms that differ from everything already exhausted (GRAVEYARD G2, F13, F16). Suggestions (your choice, justify):
(a) 4k–10k windows with relaxed D/E where tractable, prioritised by your excess-peak ranking;
(b) exchanges coupling the head's spare-capacity groups with distant full blocks (your A2d suggestion);
(c) ejection chains / long-range swaps of equal-size items between groups with different leaders that shift a leader down;
(d) a global exact-in-neighbourhood DP over the whole road with a narrow, rigorously defined move set.
Validate any improvement with `validation/check.py`, commit candidates, and record every search including zero gains.
Report gain per CPU-hour and a clear statement of what neighbourhoods are now certified locally optimal.
