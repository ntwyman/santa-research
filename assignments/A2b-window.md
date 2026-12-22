# A2b — Targeted exact window re-optimisation (H4)  (Codex, same agent as A2)

Budget: ≤ 12 CPU-min container compute; each run ≤ 5 min, 2 CPU, 4 GiB.

Context: E002 (read `experiments/E002-reference-plans/README.md` and decision D3 in BLACKBOARD) shows an external valid plan
40 min better than v14, with net gain localised: [111k,112k) −17, [59k,60k) −6, [125k,126k) −6, [46k,47k) −4, [0,1k) −3.
Policy D3: you may use those *locations* as targets. You must NOT open, read, copy, polish or diff against the content of
`/Users/nick/*.json` plans. Build any improvement solely from v14 (`data/santa_v14.json`) by your own method.

Question: can exact (or provably-optimal-within-neighbourhood) re-optimisation of v14 over a window larger than santa's
exhausted neighbourhoods (windows ≤ 28 groups; straddle_lns 36; beam_lns on 200 blocks — see GRAVEYARD G2) find a strictly
better full plan near these targets?

Mechanism to start from: pick an index window [a,b) around a target; free every v14 group whose max lies in [a,b)
(and optionally groups with items in the window); keep all other groups fixed. Items of freed groups are re-partitioned,
optionally also allowed to fill residual capacity in fixed groups whose max ≥ the item's index (cost unchanged for those).
Objective = exact global cost (offset-preserving; label clearly). Solve exactly with your oracle ideas (physical-residual DP
with UB pruning), CP-SAT (ortools in the image) or a set-partitioning MIP — your choice; justify.

Deliverables: `research/A2b/README.md` + experiment records; any improved full plan as `candidates/<name>.json` validated
with `python3 -I validation/check.py data/santas_list_capacities.json candidates/<name>.json` (record its output and sha256).
Report negative results with the window/neighbourhood definition precisely so they can go to GRAVEYARD.
Commit on a new branch `a2b-window` from current main (`git fetch`-free: main is local at /Users/nick/agents/santa-research — use
`git -C <your worktree> merge` or rebase onto the lead's main commit given in your prompt).
