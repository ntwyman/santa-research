# A1c · H7: smarter state selection at trim. A clean negative

Author A1 (Opus). Branch `a1c-selection` from 21ec4bf. Evidence: `experiments/E-A1c-01-selection/`.

**Acknowledgement.** G2's refutation of F15 is correct. My argument covered a single trim but not the per-credit pools
(CE2) or downstream trims and coalescence (CE1/CE1b). What survives is G2 §4.1: any kept set of size ≤ K−1 has a minimum
discarded cost ≤ cut *across all credits*. So an alternative rule can win only through per-credit pool costs or
through downstream effects. Each rule below targets one of those.

## Rules (selection only; pooling unchanged, so every rule is valid by G1 §1.3(c))

`research/A1c/code/levels_sel.cpp` (sha256 5eded306…8fc3) is `levels.cpp` plus partial output plus `R7_SEL`. It keeps
exactly K−1 states, then pools the rest per credit exactly as the original does.

| sel | rule | mechanism (G2) |
|---|---|---|
| 0 | original: keep `cost < cut` | baseline. In practice it keeps only ≈ 85% of the budget (avg 1,740 of 2,047 at K=2048) because of ties at the cut |
| 1 | fill: (cost, #slots ↑, largest slot ↓), keep K−1 | uses the whole budget; among ties, prefers coarse states (coalescence, CE1b) |
| 2 | credit: per-class budget ∝ class size (≥ 1 each), rule-1 order within a class | CE2: stop one credit class from being pooled at a low cost because others crowd it out |
| 3 | cost + exact one-step lookahead charge | CE1 (cost-to-go), myopic |
| 4 | cost + λ·#slots (λ = 1, 3) | CE1/CE1b: coarse states coalesce downstream, so fewer later trims |
| 5 | cost + exact two-step lookahead (all placements) | CE1, deeper |

**Validity (F10).** `tools/oracle/check.py` reports no overestimate for any rule at K = 1, 2, 4, 16 (600 cases each),
nor for rule 4 at λ = 3. Rule 0 also passes `--marker`. Tightness on the suite: 476–582 tight, between −4 and +12 of rule 0 at
each K. On G2's instances the rules give CE1: 53 / 53 / 52 for sel 0 / 3 / 5 (G2's exact-ctg rule gets 55), and CE2: 22
for all three. Short lookahead does not capture either mechanism.

## Windows (H=C=4; UB partial 294 / 1,521; exact floor 287 on the last 2k; wall time from the run log)

| rule | last 2k, K=2048 | last 2k, K=8192 | last 10k, K=2048 |
|---|---:|---:|---:|
| 0 original | **267** (1.6 s) | **280** (6.9 s) | **1350** (7.9 s) |
| 1 fill | 266 (3.4 s) | 280 (12.6 s) | 1349 (17.1 s) |
| 2 credit | 267 (3.5 s) | 280 (12.7 s) | **1351** (17.5 s) |
| 3 look-1 | 266 (3.4 s) | 280 (12.6 s) | 1349 (17.1 s) |
| 4 coarse λ=1 / λ=3 | 260 / 246 (3.5 s) | 279 (12.6 s) | 1315 (17.2 s) |
| 5 look-2 | 265 (4.4 s) | 280 (15.4 s) | 1347 (21.7 s) |
| **4×K baseline (rule 0)** | **280** at K=8192 (6.9 s) | **287** at K=32768 (~28 s) | **1427** at K=8192 (~30 s) |

**Result.** At fixed K, no rule moves the bound by more than +1 (rule 2 on 10k). Rules 4 and 5 make it worse. Every
rule costs about 2–2.5× the CPU of rule 0, because it fully sorts the candidates. Against 4×K at equal CPU, every rule
loses by 13–34 on 2k and 76–112 on 10k. **H7: clean negative for cheap selection rules.**

## Interpretation

* The selection rule changes which states are fine-grained, but the minimum path still escapes into a pooled state
  priced at about the cut (F9). Because of G2 §4.1, every rule's pools are at least as cheap as rule 0's in the global
  minimum, and on the canonical data the downstream effects (CE1-type coalescence, CE2-type credit imbalance) are too
  rare or too small to make up for that.
* Using the whole budget (rules 1 and 3 keep 2,047 instead of ~1,740) gains nothing. Extra fine states priced at the
  cut add nothing while the pool at the cut is still available.
* G2's CE1 gain needed *exact* full cost-to-go, which is as hard as the problem itself. Lookahead of one or two steps
  does not approximate it.

## Recommendation

Retire H7 for cheap rules. Remaining open (unprioritised): a rule that uses exact cost-to-go from a *previous* full
run (two-pass: run R7, then rank by cost + the first run's state-independent prefix bound). That bound is the same
for all states at a level, so it reorders nothing within a level. To matter it would need a slot-aware bound, and I see
no cheap valid one. LB compute should stay on K-scaling (E005).
