# Cycles 2–3 — result (2026-12-23)

## Headline
**The canonical 300,000-item instance is solved: OPT = 10,245,623,436 minutes**, attained by `data/ub_a2b.json`
(68,247 groups, sha256 efd2339a…7ca4). Inherited gap was 6,019; it is now 0.

## Certificate and evidence (H9, decision D14)
- Method (A2, Codex): incumbent-relative "two-ceiling last-return" relaxation. Scans the road tracking every competitor's
  running cost difference to the incumbent; prunes paths above adaptive price ceilings; any pruned path that later
  comes back is covered by a relaxed "return seed" (single room, price ≤ the real path's). Two ceilings separate plans
  with/without wasted capacity from 5-lb reservations. Final difference 0 ⇒ no plan is cheaper. `research/A2e/proof.md`.
- Independent proof + implementation review, Gemini (G3): ACCEPT-WITH-CONDITIONS; clean-room Python DP bit-identical
  on 60 random cases and long real slices; 41,817 adversarial checks, 0 overestimates; three mutants caught.
- Independent proof review + adversarial attack, Claude (A1e): no flaw; 51,802 evaluations incl. ~36,500 with
  deliberately suboptimal incumbents, 0 violations; real-scale controls reproduce v14's six known gains exactly.
- Independent full replay (E007, lead): exact match (4.66 × 10^9 states, 89 merges, 22,824 cutoffs, final 0).
- UB validated by the independent checker. **Not machine-checked** (no proof assistant).

## Other results of these cycles
- UB: whole-road exact window sweeps (1k aligned/shifted, 2k aligned/shifted) found no gain beyond A2b (consistent with optimality).
- R7 family LB: K-scaling 617,457 → 620,055 → 621,222 → 621,297 (K=98,304); binding relaxation at large K is the
  aggregate exit (A1d); H=C=5 gives 621,857 at K=32768 (replay E006 running). R7's relaxation gap to OPT ≈ 1,579.
- Retired: LP / hybrid (G6, G7), cheap trim-selection rules (G11). F15 refuted by G2.

## Usage (approx.)
Cycle 2: ~1.4 CPU-h; overnight (D12): A1d 6.1 CPU-h, A2e 2.6 CPU-h, E005 8.5 CPU-h, E006 partial, reviews < 3 CPU-h.
Two Codex usage-limit pauses (resumed from checkpoints); no credits bought. Gemini used for G1–G3 reviews only.

## Possible follow-ups (owner's choice)
1. Tidy `research/A2e/proof.md` per reviewer notes into a single self-contained certificate document (no new math).
2. Machine-checked verification (e.g. a certificate checker small enough to verify formally) if a stronger guarantee is wanted.
3. Generalise the method to other instances / write up.
