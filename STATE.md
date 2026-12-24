# STATE — santa-research checkpoint

Last update: 2026-12-24 (lead) — **PROJECT WRAPPED UP**, release tag `v1.0-certified-optimum`

## Checkpoint

**GLOBAL OPTIMUM CERTIFIED (D14): OPT = 10,245,623,436 = cost of `data/ub_a2b.json`.** Certificate: A2e two-ceiling last-return relaxation (H9) returns LB = UB; self-contained statement `research/A2e/certificate.md` (reviewed version: `proof.md`). Evidence: author proof `research/A2e/proof.md` (A2, Codex); independent proof + implementation reviews G3 (Gemini, ACCEPT-WITH-CONDITIONS; clean-room Python DP bit-identical) and A1e (Claude, no flaw; 51,802 adversarial evaluations, 0 violations); independent full replay E007 (exact aggregate match); clean-room independent reimplementation A4 (final 0, F22); Lean 4 `optimality_canonical` (F20, conditional on run-table semantics); UB verified by independent checker. Not machine-checked (no proof assistant).

| Quantity | Value | Evidence level |
|---|---:|---|
| Data | `data/santas_list_capacities.json` sha256 1cd1b759…778f, n=300,000, Σc=6,824,638, W=100, L=3 | verified (hash + independent checker) |
| **UB (accepted, A2b)** | **10,245,623,436** (68,247 groups), `data/ub_a2b.json` sha256 efd2339a…7ca4 | **verified** by lead with independent `validation/check.py` (E-A2b-window/lead_validation.json); A2b audit: 66,355 v14 groups frozen, 6 windows exactly re-optimised; built from v14 only, targets from E002 locations (D3) |
| Previous UB (v14) | 10,245,623,476, `data/santa_v14.json` sha256 92bcaac9…6a25 | verified |
| Volume LB | 10,245,575,846 | verified (independent) |
| **LB (certified, H9 two-ceiling)** | **10,245,623,436** | **accepted** (D14): see header |
| LB (R7 K=98,304 H=C=4) | 10,245,621,297 | **accepted** (D13): E005 both engines agree; same proof (valid all K, G1) |
| Previous LB (R7 K=32768) | 10,245,621,222 | accepted (D11) |
| Previous LB (R7 K=8192) | 10,245,620,055 | accepted (D8) |
| Previous LB (R7 K=2048) | 10,245,617,457 | accepted (D7): replayed E001 (both engines) + A1 full replay; proof audits A1 (Claude) and G1 (Gemini, ACCEPT for all K ≥ 1, part 1 committed before reading A1); adversarial A2 (Codex) 0 overestimates/5,832; not machine-proved |
| External reference (not adoptable) | 10,245,623,436 (`marco_suson_solution.json`, valid, −40 vs v14) — see E002 | reference only; proves v14 suboptimal |
| **Gap (accepted)** | **0** (certified optimum, D14) | was 2,139 with R7 K=98,304 |
| Best R7-family LB | 10,245,621,297 (H=4, K=98,304, accepted); 10,245,621,857 (H=C=5, K=32768; E006 both engines agree) | R7 relaxation gap vs OPT = 1,579 |

## Active assignments (cycle 1, started 2026-12-22)
See `assignments/`. Lead agent 10416c47-5707-491d-a5fe-0a3cc27dfb84 (workspace wks_744d5c5a5ce4ffb2). Paseo server srv_zcvAqFf6vuZe.

| ID | Role | Model | Branch / worktree | Agent id | Status |
|---|---|---|---|---|---|
| A1 | Theory / fresh eyes | claude-opus-5-5 (Fable 5.2 failed: out of usage credits, 14:04; switched, no artifacts lost) | a1-theory (wks_77ef784db24f2547, ~/.paseo/worktrees/1sbbnlel/a1-theory) | a298963f-0ddb-4878-ae4c-d1269ad22a41 | A1 done+merged (afad59c, 6.5 CPU-min): audit no gap (author-only); H6 K-scaling proposed (confirmed E003). A1b done+merged (f3bc48a, ~34 CPU-min): LB at K=32768 exact on end windows; est. UB slack ≈1,260 (conj.). A1c done+merged (H7 negative). A1d done+merged (H=C=5 +560 provisional). A1e done+merged (no flaw in H9). Idle |
| A2 | Adversarial exact / review | codex gpt-6.3-astra | a2-adversarial → a2b-window (wks_85049b50de5e95e9) | 127ad075-6872-4061-bf0e-8753bdb80e05 | A2 done+merged (9e8200a, 47 CPU-s); A2b done+merged (d29e8d9, 8.0 CPU-min): **new UB −40**. A2c merged (no gain, F13). A2d scale test (branch a2d-scale @ 6539e27) paused 16:15–18:32 (Codex usage limit); A2d done+merged (no gain). Cycle 3: A2e long-range UB (branch a2e-longrange @ 4ffa502), paused 21:50–23:37 (Codex limit); A2e done+merged: no UB gain; claim H9 (LB = UB) ACCEPTED D14. Idle |
| A3 | Set-partitioning LP / dual cert | claude-opus-5-5 | a3-lp → a3b-hybrid (wks_42b5dba449077541) | 9c16a52d-af94-4250-8953-7a4375f7d7fb | A3 done+merged (0bab25d, 6.8 CPU-min; H1 refuted); A3b done+merged (fa45211, 1.9 CPU-min; H5 parked). Idle, released |
| G1 | Independent R7 proof review | antigravity gemini-4-neon (fixed credits) | g1-review (wks_e65521ff6e52d340) | 5e89cade-3366-42fb-9efd-5c9a78cbaccb | done+merged: ACCEPT all K. Closed |
| G2 | Short review of F15 (trim optimality) | antigravity gemini-4-neon (fixed credits) | g2-review (wks_f4fa75b84d413f57) | ce14a5b2-8588-4c68-aa28-116ea28a6ca3 | done+merged: F15 refuted. Closed |
| G3 | Independent proof review of H9 | antigravity gemini-4-neon | g3-review (wks_861c9e0845ca2557) | 9b292df2-7ef7-4fc0-9354-fd79faa7b832 | done+merged: ACCEPT-WITH-CONDITIONS (met). Closed |

## Budget (provisional, start_here.md §6)
≤3 concurrent specialists; per run ≤5 min wall, 2 CPU, 4 GiB; cycle target ≤30 CPU-min solver work.
Spend so far (measured): lead 6.3, A2 0.8, A3 6.8, A3b 1.9, A1 6.5, A2b 8.0 = 30.3 CPU-min (cycle target reached). Owner-approved extension D5: R7 K=8192 both engines E003 done (34.7 CPU-min, gain 2,598); E004 K=32768 both engines running (est. 60–80 CPU-min each). Remaining allocations: A2b ≤12, A3b ≤5, A1 ≤8 → may reach ~39; will report if exceeded 30.

## Cycle 2 (from 2026-12-22, D9: 4 CPU-h)
Used: A2c 5.6 + A2d 37.2 + A1b ~34 + G2 <1 + A1c 4 ≈ 81 CPU-min of 240. E004 under D5, E005 under D10.

E005 (D10): R7 K=98,304 both engines started 2026-12-22 ~16:40 UTC, ~3–4 h wall.

## Cycle 3 (overnight 2026-12-22/23, D12 CPU pre-authorized)
A1d: where/which R7 relaxation loses the remaining ≈2,139. A2e: long-range UB moves. E005 done: K=98,304 accepted (+75). E006 (started ~00:35 UTC): R7 H=C=5 at K=32768 and K=98,304, both engines (4 containers, 1 CPU each; est. 2–8 h).

H9 ACCEPTED (D14). E006 done: H=5 K=32768 = 10,245,621,857 on both engines (≤ OPT, consistent); K=98,304 H=5 runs stopped by lead at ~01:40 UTC (no longer decision-relevant).

## Cycle 4 (from 2026-12-23 09:00 GMT; owner: "go ahead with all three follow-ups")
Budget (lead-set, within owner instruction): ≤ 6 CPU-h total. Follow-up 1 (certificate.md) done (A2f, unreviewed text → reviewed by A4 as spec).
| ID | Task | Model | Branch | Agent | Status |
|---|---|---|---|---|---|
| A1f | Lean 4 formalisation (problem, identity, abstract last-return theorem, instantiation) | Opus | a1f-lean | a298963f-0ddb-4878-ae4c-d1269ad22a41 | A1f+A1g merged (F19, F20): Lean end-to-end theorem `optimality_canonical`, conditional only on run-table semantics. Idle |
| A4 | Clean-room full-scale reimplementation from certificate.md (≤2 CPU-h) | Opus | a4-cleanroom (wks_f2d5ce7836233e36) | e4bcfce8-89a4-47a6-b54e-4bcc1cd6407f | done+merged (F22): independent reproduction final 0. 1.87 CPU-h. Idle |
| A2g | Generality: new instances, other parameters, general sizes (≤3 CPU-h) | Codex | a2g-general | 127ad075-6872-4061-bf0e-8753bdb80e05 | A2g done+merged (F21, 2.9 CPU-h, author-only). Idle |
Write-up: `reports/writeup.md` (lead). **Cycle 4 complete** (2026-12-23 ~11:00 UTC): ≈4.9 CPU-h used of 6. No active work; watchdog deleted. 

## Cycle 5 (from 2026-12-23; owner: "go ahead with 2 & 3")
Budget (lead-set): ≤ 4 CPU-h.
| ID | Task | Model | Branch | Agent | Status |
|---|---|---|---|---|---|
| A5 | Literature / novelty check (web, generic queries only) | Opus | a5-literature (wks_afbe022a9e58db22) | 1097509f-abf3-4e97-bc8c-82de03978093 | done+merged (F23). Idle |
| A4b | Independent review + stress test of A2g generality (≤3 CPU-h) | Opus | a4b-general-review | e4bcfce8-89a4-47a6-b54e-4bcc1cd6407f | done+merged (F24, 2.6 CPU-h). Idle |

**Cycle 5 complete** (2026-12-23 ~19:30 UTC): ≈2.6 CPU-h used of 4.

## Wrap-up (2026-12-24)
README added; write-up finalised with verified references (A5b); Lean project builds from main; all specialist worktrees clean and merged, Paseo workspaces archived; release tag `v1.0-certified-optimum`. No active work, no schedules. Possible future work: README §"Possible follow-ups" in reports/cycle2-3.md and A4b next steps (adaptive room width; clean-class cap) for hard families.

## Next action
Collect E001; collect A1–A3; route strongest claim to independent review; brief Nick.

## Recovery
Reconcile `git worktree list`, branches a1/a2/a3, and Paseo `list_agents` against the table above; collect results from branches before relaunching anything.
