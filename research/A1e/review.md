# A1e · Adversarial review of A2e "two-ceiling last-return" (H9)

Reviewer A1 (Claude Opus). Branch `a1e-attack` from 1598dfc. I did not read `research/G3/`. Evidence:
`experiments/E-A1e-attack/`, code in `research/A1e/code/`.

## Verdict

**No counterexample found. The argument is sound as far as I can check, and the engine behaved soundly in every
adversarial test.** This review cannot verify the full-data computation itself (the 300k run, its checkpoint
continuity, and its zero-omission record). A lead replay is still needed. The verdict is *no flaw found*, not *proved*.

## 1. Adversarial tests (priority)

The property tested: for any instance and any incumbent profile U, the reported value
`r = min(J_0+1, minimum stored final price)` must satisfy `r ≤ OPT − F(U)`. A value of 0 reported when
OPT < F(U) would be a violation.

**Engine under test.** `research/A1e/code/road_attack.cpp` is A2e's `road.cpp` with four constants made into macros:
the pressure-ceiling numbers 18/5/80 (CBASE/CDIV/CMAX) and the J growth period 8 (GPER). The proof allows any
predetermined ceiling that rises by at most 1 per step, and the code still asserts this. I also added counters.
Builds use `-DREENTRY -DSPLIT -DPRESSURE` like the real run, but **without `-DTAIL`**, so that small `LIMIT` values
force J cutoffs on small inputs. `-DSTRESS` (D = 2 slots) forces two-room merges.

**Why the author's own tests are not enough.** On inputs of 6–12 items the default ceilings are ≥ 18, so relative
prices almost never leave the ceiling: the clean-class return seeds are not exercised. With `-DTAIL`, the paid cap is
≥ 1,000,000, so J is never cut.

| batch | instances | incumbents U | builds × A × LIMIT × offset | evaluations | violations |
|---|---|---|---|---:|---:|
| 1 | 5–10 items, canonical-style alphabet incl. 50–100, exact OPT from `tools/oracle/exact.py` | optimal; optimal + 1 extra group; worse leader; split twos; random greedy ×2; all singletons; volume rise set (infeasible, b ≥ 0); rise set + random leaders; random leader sets with B ≥ V | ceilings 0 (A = 0, 1; LIMIT 0/1/2/8; offsets 0, 7) and default (A = 0; LIMIT 0/1/8) | 12,196 | **0** |
| 2 | 5–12 items, same families | same | STRESS + ceiling 0; ceilings rising 0..3 and 1..6 (GPER 2, 3); STRESS + rising; A ∈ {0,1,2,3}; LIMIT 0/1/3; offsets 0, 3, 1173 | 38,625 | **0** |
| 3 | **real data slices** of 25–50 items at their original offset; exact OPT from my exact DP (validated on 1,562 + 372 oracle cases) | UB restricted to the slice; best of 150 best-fit plans; random greedy; rise set | ceiling 0; default; rising 0..3; STRESS | 981 (+2 slices skipped by the oracle, 3 OOM kills) | **0** |

The tests reached every part of the relaxation. Across batches 1 and 2:
- clean seeds generated in about 34,600 evaluations, paid seeds in about 42,900;
- J cutoffs in about 43,300;
- two-room merges in about 15,300;
- the final minimum descended from a return seed in about 2,200;
- the J₀+1 fallback was the reported value in about 31,300;
- U strictly suboptimal in about 36,500, with the improvement found exactly in about 76% of those.

No evaluation had omitted width or excess transitions.

**Positive controls at real scale** (`research/A1e/code/control.py`, `experiments/E-A1e-attack/controls.txt`). v14 is
suboptimal by 40 through six local changes. Each slice was cut at points where no group of either v14 or the UB
crosses the boundary, so F(v14|slice) − F(UB|slice) equals the known gain exactly. Claimed configuration (default
ceilings, A = 36, K = 20,000), true original-index objective:

| region | slice | gain | U = v14 reported | U = UB reported |
|---|---|---:|---:|---:|
| 124.8k | [124776, 126203) | 8 | **−8** | 0 |
| 110.8k | [110562, 112541) | 16 | **−16** (also at K = 200) | 0 |
| 58.8k | [58733, 60822) | 6 | **−6** | 0 |
| 45.8k | [45603, 47576) | 4 | **−4** | 0 |
| 201.8k | [201781, 203284) | 3 | −19 (sound; looser than the known 3) | 0 |
| head | [0, 1173) | 3 | **−3** | 0 |

With ceilings forced to 0, every improvement has to leave the ceiling and come back through a seed. That gives
−56 / −55 for the 16 and 8 slices and −22 / −26 for the UB, all sound. With the renumbered objective (OFFSET = 0)
all results are also sound.

**Operational finding (not a soundness issue).** Slices whose boundaries cut through groups give the truncated
incumbent a high b near the top. Combined with large original-index offsets, the clean class has no state cap and
exceeds 3 GB. The full run is feasible only because the actual b on the UB never exceeds 4 (stated in the proof).

## 2. Proof review (independent derivation)

I re-derived the argument from `proof.md` without relying on the author's tests.

1. **Reservation reduction and exact-fill/dominance.** These match the R7 versions reviewed earlier (G1). Dominance
   in `residual.h` drops a state only if a key with two rooms merged (sum ≤ 19) at the same (e, credit) has no higher
   price. The total room is the same, so the waste class is the same, and the elimination chain ends because the room
   count strictly falls.
2. **Peak bound h (clean).** `h_i(e) = max(A − C_i, h_{i−1}(t) + u_{i−1}(t − b_{i−1}))` with `h_0 = A`. By induction,
   for a path that stays inside every future ceiling (including the terminal d₀ ≤ 0), `d_i + h_i(e_i) ≤ A`. This
   needs h to be **nondecreasing in e**, which holds (t(e) is nondecreasing and the charge is increasing). The proof
   should state this explicitly. It matters because after an exact-fill exchange the representative's excess can be
   *lower* than the real path's.
3. **Last return with rising ceilings.** At a return, `d_{i+1} > C_{i+1}` and `d_i ≤ C_i ≤ C_{i+1} + 1`, so the charge is
   ≤ 0 and e ≤ b_i. The code adds e = b_i seeds exactly when `bound[i] > bound[i+1]` or `growth(i)`. The seed price
   `C_{i+1} + 1 + charge` is ≤ d_i. The seed room `(100e + s − 2c)/5` is ≥ the real total room by the slack equation.
4. **Two classes.** w never decreases along physical paths, and the seeds, exchanges, dominance and two-smallest
   merge all preserve the class. "Inside" is defined per class. A clean-inside path that buys a pair and lands above
   J has simply *gone outside*, and its later return is seeded. A paid seed priced at `J_{i+1} + 1 + charge` is valid
   for either predecessor class because J ≤ C. The paid seed room `floor((T−1)/5)` is ≥ the real room because w ≥ 1.
   `J_i ≤ J_{i+1} + g_i` holds in code (`second = min(second + growth(i), bound[i])`, and cuts only lower it). f
   subtracts g, and the zero-slack raise (w > 0 and s = 0 imply e ≥ 1) is valid. Seeds at layer i use J_{i+1},
   because `trim_paid` for layer i runs after seed generation.
5. **Are pruned paths covered?** Yes. A state is removed (by the h/f test or a K-cutoff) only when its score is above
   the current class ceiling. Its real path has price ≥ the representative's and excess ≥ the representative's, so by
   monotonicity the real path must itself go outside at some later cut, or end with d₀ > 0, or end above J₀. In the
   first case it has a later last return whose seed covers it. In the other cases `J₀ + 1 ≤ d₀`, because J₀ ≤ C₀ = 0.
   Adaptive cutoffs lower J only after seeds for that layer have used J_{i+1}, so the "fix the ceilings afterwards"
   step is consistent.
6. **U need not be feasible.** Only b_i ≥ 0 is used. My tests included infeasible U (the rise set), with no
   violation.

**Minor presentation issues (not gaps).**
- State monotonicity of h and f in e.
- The "Complementary global relaxation" section states nonincreasing ceilings, while SPLIT uses rising ones. Point to
  the pressure-section argument (e = b_i seeds).
- Say explicitly that the reported `J₀ + 1` also covers clean paths that end outside (C₀ + 1 ≥ J₀ + 1).

## 3. What still needs doing before promotion

1. Replay of the full 300k SPLIT run (`replay.sh`), with zero omitted transitions and correct checkpoint continuation.
2. A code-level review of the slot encoding with one large slot (`seed.h`) beyond what my tests reached.
3. G3's independent proof review.

My results are evidence, not proof: no counterexample was found in 51,802 evaluations across all three batches,
and all 22 completed real-scale control runs came out sound (another 7 runs were killed for memory and gave no
result).
