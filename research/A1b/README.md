# A1b · Splitting the gap: relaxation loss vs real UB slack (route R2)

Author A1 (Opus). Branch `a1b-floor` from main d5a2bbc. Evidence in `experiments/E-A1b-01-exact-floors/`.
Labels follow COMMON.md: [exact] = exact computation by a tested exact program, [empirical], [conj], [thm].

## Tools (new, all oracle-tested; F10 discipline)

`code/exact_window.cpp` is an exact DP for the **suffix-partial floor** `E(a) = min over ALL plans P of Σ_{t≥a} u_t x_t(P)`.
It uses the same transitions as levels.cpp (reservation game plus exact-fill exchange, both exact by the accepted R7
proof). It differs in three ways: **no trim, no aggregate level, 31 slots**. Merges (more than 31 slots) and drops
(e > 11) are counted, and a result is called exact only when both are 0. Pruning drops a state when
`cost + h > U`, where `h(i,e) = Σ_{t∈[a,i)} max(0, e − #rises in [t,i))`. h is a valid lower bound on the remaining
partial charges, so the answer is exact whenever `E ≤ U`. Two further modes:

* **Conditional mode.** Absent items are given size 0, and the last index carries weight `L+1+low`. This computes the
  exact optimum over a freed set of UB groups, with every other group frozen and the true cost `Σ(4+max)`.
* **Beam mode** (`EW_BEAM`, no pooling). Only real reservation paths survive, so the result is an **upper** bound on
  `E(a)`. Combined with R7 as a lower bound, this gives a sandwich.

Tests (`code/test_exact_window.py`, `code/test_conditional.py`, run in the container):
* 1,562 exact equalities against `tools/oracle/exact.py` on the oracle suite. These cover a = 0, where `vol + E(0) = OPT`,
  and interior a, where `E(a) = solve(c[a:], L=0) − Σ V`. Each case also checks pruning tightness: U = exact gives
  the same value and U = exact − 1 gives INF.
* 372 brute-force equalities for conditional mode.
* 0 failures. Ten suite cases are outside the alphabet or have n = 14, and were skipped.

## Results

### Suffix windows (UB = A2b plan; v14 is identical on these indices)

| m | a | UB partial | R7 K=2048 | 8192 | 32768 | 65536 | exact floor E(a) | how |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 500 | 299500 | 76 | 68 | 68 | 68 | 68 | **68** [exact] | full DP, 0 merges/drops, 1.49M states |
| 1000 | 299000 | 166 | 148 | 155 | 155 | 155 | **155** [exact] | sandwich: beam 155 = R7 155 |
| 1500 | 298500 | 250 | 222 | 235 | 238 | 238 | **238** [exact] | sandwich |
| 2000 | 298000 | 294 | 267 | 280 | 287 | 287 | **287** [exact] | sandwich |
| 4000 | 296000 | 611 | 546 | 566 | 574 | — | ≥ 574 | beam found nothing ≤ U (too greedy) |
| 10000 | 290000 | 1521 | 1350 | 1427 | 1470 | — | ≥ 1470 | beam failed; exact DP ran out of memory |

* **R7 relaxation loss relative to the exact floor** [exact]: at K=8192 it is 0 / 0 / 3 / 7 for m = 500 / 1000 / 1500 /
  2000. At K=32768 it is **0 on every exact window**. At K=2048 it is 0 / 7 / 16 / 20.
* **UB partial minus floor is a boundary effect, not slack.** The values are 8 / 11 / 12 / 7 and do not grow with m. The
  partial objective does not charge the excess or slack that a suffix plan hands on to lower indices.
  - Conditional exact test on the last 500 items [exact]: free the UB's 114 groups with leader ≥ 299500 (501 items).
    The exact optimum is **76 = the UB value**. So the 8-minute partial "slack" cannot be realised: the UB is optimal
    on that freed set. The splice that item 1 asks for therefore yields nothing here.
  - Interior conditional windows [exact, 0 merges/drops]: free the UB groups with leader in [A, A+500) for
    A = 297500, 297000, 296500, 296000 (112–116 groups and 492–503 items each). Exact optimum = UB value in all
    four (59, 89, 75, 89).
  - In total, **the UB is exactly optimal on five consecutive freed sets covering leaders in [296000, n)**. These checks
    have no residual or excess limits, unlike A2b's D/E-restricted windows. They do not cover rearrangements that
    cross window boundaries or are larger than a window.

### Global K-scaling (lead's E003/E004 plus my runs)

Gap against UB 10,245,623,436 is 5,979 / 3,381 / **2,214** at K = 2048 / 8192 / 32768. The K=32768 value
10,245,621,222 is from E004's levels engine and is not yet accepted. Successive gains are 2,598 and 1,167, ratio
ρ = 0.449.

## Estimate: how much of the 3,381 is UB slack?

* **Geometric fit** [empirical/conj]. Fitting `gap(K) = S + A·ρ^{log4(K/2048)}` through the three global points gives
  **S ≈ 1,260 (UB slack)**. Under this fit, the LB loss is ≈ 2,120 of the 3,381 at K=8192 (63%) and ≈ 950 of the
  2,214 at K=32768. The window ratios vary (0.54 then 0 on 2k; 0.40 on 4k; 0.56 on 10k), so I would put S in a band of
  roughly **500 to 2,000**, not at a point value.
* **Local exact evidence** [exact]. There is no UB slack at the ~110-group window scale on [296000, n). R7 at K ≥ 32768
  equals the exact floor on every suffix window up to 2,000 items. If S ≈ 1,000 or more, the slack must sit elsewhere:
  A2b and E002 found it at specific places, e.g. −17 near 111k. Or it must require rearrangements larger than these
  windows. It is not spread evenly.
* **Conclusion.** **Both** sides still matter. At K=8192 LB relaxation loss is about 40–85% of the gap (central estimate 63%). At
  K=32768 roughly half the remaining 2,214 is probably UB slack.

## What to fund next

1. **LB: raising K is the only demonstrated lever.** K=98,304 fits the code guard (K ≤ 100,000), so no type widening is
   needed. G1's `size_t` fix is only required above 100,000, and becomes essential above 16.7M. At ρ ≈ 0.45 per 4×,
   the prediction is a **gain of about 550–650** (gap ≈ 1,600) for about 3 CPU-hours per engine. This is an
   extrapolation from E004's 3,695 CPU-s. Running the H=4 levels in parallel inside each step could cut wall time up to
   4× and is pure engineering.
2. **[RETRACTED — refuted by G2, research/G2/review.md]** ~~Do not prototype a cost-to-go-ranked trim [thm].~~ A pooled state must be able to follow every discarded
   witness's plan at the same charges, so its cost must be ≤ the minimum discarded cost. Keeping only states cheaper
   than the K-th smallest cost already makes the minimum discarded cost equal to the cut, which is the largest value it
   can take under any choice of at most K−1 kept states. So any other ranking, whether by cost-to-go or a heuristic,
   gives a pool that is at least as cheap and has the same maximal capacity. It cannot weaken the teleport loss
   identified in F9, and it cannot raise the pool's cost. A useful change must give the pool **less capacity**, i.e.
   preserve fragmentation. Cheap forms of that were already falsified in F9. Nothing was prototyped, so no oracle run
   was needed.
3. **UB.** Fixed exact windows of about 110 groups found nothing near the end. A2c's sweep should target regions where
   the gap profile grows fastest and use windows larger or shifted relative to these. `exact_window` in conditional
   mode can certify a freed set (40–90 s and ≤ 1.1 GB per ~500 items). It reports the value only. It cannot yet
   reconstruct a plan, so an improvement found this way still needs a constructive solver.

## Limitations

* Exact floors were obtained only for suffix windows ≤ 2,000 items. The m = 1,000 exact run hit the 2 GB limit, and the
  beam fails on 4k and 10k windows.
* Partial floors are not additive pieces of the global gap.
* The extrapolation of S assumes geometric decay in K. It is a conjecture.
* Conditional optimality is window-local; it does not say anything about plans that rearrange across windows.
