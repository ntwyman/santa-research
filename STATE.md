# STATE — santa-research checkpoint

Last update: 2026-12-22 (lead, cycle 1 start)

## Checkpoint
| Quantity | Value | Evidence level |
|---|---:|---|
| Data | `data/santas_list_capacities.json` sha256 1cd1b759…778f, n=300,000, Σc=6,824,638, W=100, L=3 | verified (hash + independent checker) |
| UB (v14) | **10,245,623,476** (68,247 groups), `data/santa_v14.json` sha256 92bcaac9…6a25 | **verified** by independent `validation/check.py` and inherited `check_v14` |
| Volume LB | 10,245,575,846 | verified (independent) |
| R7 reservation LB | 10,245,617,457 | inherited; **replayed** E001 (both engines, new env) ; proof audit pending (A1, A2). NOT yet accepted |
| External reference (not adoptable) | 10,245,623,436 (`marco_suson_solution.json`, valid, −40 vs v14) — see E002 | reference only; proves v14 suboptimal |
| Accepted LB | 10,245,575,846 (volume) | — |
| Gap (accepted) | 47,630 | — |
| Gap (if R7 accepted) | 6,019 | — |

## Active assignments (cycle 1, started 2026-12-22)
See `assignments/`. Lead agent 10416c47-5707-491d-a5fe-0a3cc27dfb84 (workspace wks_744d5c5a5ce4ffb2). Paseo server srv_zcvAqFf6vuZe.

| ID | Role | Model | Branch / worktree | Agent id | Status |
|---|---|---|---|---|---|
| A1 | Theory / fresh eyes | claude-opus-5-5 (Fable 5.2 failed: out of usage credits, 14:04; switched, no artifacts lost) | a1-theory (wks_77ef784db24f2547, ~/.paseo/worktrees/1sbbnlel/a1-theory) | a298963f-0ddb-4878-ae4c-d1269ad22a41 | A1 done+merged (afad59c, 6.5 CPU-min): audit no gap (author-only); H6 K-scaling proposed. Idle |
| A2 | Adversarial exact / review | codex gpt-6.3-astra | a2-adversarial → a2b-window (wks_85049b50de5e95e9) | 127ad075-6872-4061-bf0e-8753bdb80e05 | A2 done+merged (9e8200a, 47 CPU-s); now A2b H4 window reopt |
| A3 | Set-partitioning LP / dual cert | claude-opus-5-5 | a3-lp → a3b-hybrid (wks_42b5dba449077541) | 9c16a52d-af94-4250-8953-7a4375f7d7fb | A3 done+merged (0bab25d, 6.8 CPU-min; H1 refuted); A3b done+merged (fa45211, 1.9 CPU-min; H5 parked). Idle, released |
| G1 | Independent R7 proof review | antigravity gemini-4-neon (fixed credits) | g1-review (wks_e65521ff6e52d340) | 5e89cade-3366-42fb-9efd-5c9a78cbaccb | running |

## Budget (provisional, start_here.md §6)
≤3 concurrent specialists; per run ≤5 min wall, 2 CPU, 4 GiB; cycle target ≤30 CPU-min solver work.
Spend so far (measured): lead 6.3, A2 0.8, A3 6.8, A3b 1.9, A1 6.5 = 22.3 CPU-min. Remaining allocations: A2b ≤12, A3b ≤5, A1 ≤8 → may reach ~39; will report if exceeded 30.

## Next action
Collect E001; collect A1–A3; route strongest claim to independent review; brief Nick.

## Recovery
Reconcile `git worktree list`, branches a1/a2/a3, and Paseo `list_agents` against the table above; collect results from branches before relaunching anything.
