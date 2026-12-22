# A1 · Routes to global gap reduction (6,019 min)

All measurements are from E-A1-01 (`experiments/E-A1-01-gap-profile/`). "Partial gap at a" means
`G(a) = Σ_{t≥a} u_t x_t(v14) − min_σ cost_σ(a)`, the v14 suffix excess minus the R7 partial lower bound. This quantity is
valid for every plan (r7-audit.md). It is an *upper bound* on R7's relaxation loss plus v14's slack **for the suffix
objective**. It is not a decomposition of the global gap.

## Key empirical finding (drives everything below)

* **The gap accrues uniformly** [empirical]. `G(a)` grows almost linearly from 0 at a = n to 6,019 at a = 0.
  Per-10k-block increments are min 114, mean 202, max 328. No region concentrates the gap.
* **Most of it on windows is trim loss** [empirical]. On the suffix windows [n−m, n), with H=C=4:

  | window | K=2048 | 8192 | 32768 | 65536 | 8192, H=C=5 |
  |---|---:|---:|---:|---:|---:|
  | last 2k (v14 partial 294) | 267 (gap 27) | 280 (14) | 287 (7) | 287 (7) | 280 (14) |
  | last 10k (v14 partial 1,521) | 1,350 (171) | 1,427 (94) | — | — | — |

  The gap roughly halves per 4× K, then plateaus at 7 on the 2k window. Even at K=65,536 there are still 3,081 trims, so
  that run is not exact. Raising H to 5 does not help. Interpretation [conj]: most of the 6,019 is R7 relaxation loss,
  not v14 slack. Extrapolating the 10k ratio gives a full-data K=8192 gap of about 3,300 (gain ≈ 2,700). This argues
  **against** funding more primal search (consistent with GRAVEYARD G2).
* **Three cheap "smarter trim" mechanisms are falsified** [empirical, all sound, all tested at K=2048]:
  1. Pareto (cost, waste) frontier instead of independent minima, in both pools and aggregate. Cross-history
     combination happened in 60,134 trims (total waste gap 308,460 lb on the full run), yet the bound gain is 0 on the
     2k window and +3 on the 10k window.
  2. Dropping discarded states dominated by a kept state (first-fit certificate that their slots pack into the kept
     state's slots). 365,853 states dominated on the 2k window; bound change 0. The first undominated discarded state
     still costs about `cut`.
  3. Graded coarsening (each discarded state keeps its top-k slots and merges the rest, held in its own budget K2; only
     the overflow is pooled). Gain +1 on the 2k window (gap 26) at ~2× CPU, which is worse than raising K at equal CPU.

  **What this tells us:** the loss is not the fictitious waste and not the loss of dominated states. It is that the
  cost-ranked cut keeps some fully defragmented pool **at cost ≈ cut**, and the minimum path "teleports" into it.
  Raising K helps only because `cut − min` grows with K.

## R0 (comment on H1, not developed): LP versus suffix-type bounds

* **The plain set-partitioning LP does not dominate `LB_vol`** [thm, tiny certificate]. Take three items of size 45,
  W=100, L=3, which uses the canonical alphabet. Columns: {0},{1},{2} cost 4,5,6; {0,1} cost 5; {0,2} and {1,2} cost 6.
  The LP has `x = ½` on the three pairs, value 8.5. The dual `π = (2.5, 2.5, 3.5)` is feasible, so the LP value is
  ≤ 8.5. Meanwhile `LB_vol = OPT = 10`. In general the LP only sees `Σ_{max g ≥ t} x_g ≥ S_t/W` and misses the ceilings.
  By the lift–waste identity (framing I4), the volume bound's rounding credit is `Σ s_t / W ≈ 148,617` min on the
  canonical data, and the LP has to earn it through packing structure.
* **Fix:** add the valid suffix-cover cuts `Σ_{g: max g ≥ t} x_g ≥ V_t` with duals `μ_t ≥ 0`. A column with leader h then
  has reduced cost `L+1+h − Σ_{i∈g} π_i − Σ_{t≤h} μ_t`. The μ-part is constant per leader, so exact pricing is still one
  0/1 knapsack per leader (`O(nW)` with the DP shared across leaders). With these cuts, LP ≥ `LB_vol`. Whether LP+cuts
  ≥ R7 is **open**. R7 is a nearly exact DP with a trim loss; LP+cuts has an integrality gap of unknown size.
  Recommended A3 check: LP+cuts on the last-2k suffix (partial objective, original indices) against R7 partial 287 and
  v14 partial 294.

## R1 (leading): close the trim loss. Scale R7 where it pays, and find a reduction that beats raw K

* **Question.** Is the global gap mostly R7 trim loss (in which case UB = OPT is plausible), and can that loss be removed
  by something cheaper than 4× K per halving?
* **Mechanism.** R7 with no trims, no merges and H larger than the maximum excess is an exact reformulation:
  reservation equivalence plus the exact-fill exchange, both exact. So `OPT − LB(K)` is pure state-reduction loss.
  Raising K is sound, needs no new proof, and changes only resources.
* **Limits.** At ~2× gap reduction per 4× K, closing 6,019 by brute force is infeasible (each halving quadruples CPU).
  The 2k window plateaus at 7. Three cheap smarter reductions have been falsified (above). The surviving idea is to put
  **cost-to-go into the trim ranking** (rank by `cost + h(state)`, where h is a valid slot-aware lower bound on the next
  few steps). That way the pool's cost is no longer ≈ the minimum. Pooled cost must stay ≤ every discarded state's
  *cost*, so h may only reorder which states are kept, never relabel costs. Untested.
* **Minimal falsification (global, cheap in mind-time, about 13 CPU-min).** Run the unchanged R7 on the full data at
  K=8192, H=C=4. The prediction from the windows is an LB of about 10,245,620,100 (gain ~2,700). **This needs Lead
  approval**: it is longer than the 5-minute per-run cap but is an otherwise unchanged, already-audited program, and
  it would be a new global LB only after replay and review.
  **Falsified if** the gain is < 1,000. That would mean the window scaling does not transfer globally, and the gap
  structure lies elsewhere (aggregate or merge, or real UB slack).
* **Continue criterion.** If gain ≥ 1,500, fund (i) K=32768 as a parallel, memory-checked run (~1 CPU-hour), and (ii) a
  cost-to-go-ranked trim prototype. The prototype must beat 4× K at equal CPU on the 2k and 10k windows and pass
  exact-oracle fixtures before any full run.

## R2: settle the 7-minute window floor. Exact partial optimum and a realisable argmin

* **Question.** On the last-2k window the bound plateaus at 287 against v14's 294. Is this residual relaxation (H=4
  aggregate, merges, remaining trims), or does v14 really pay 7 more suffix excess than the best suffix plan?
* **Mechanism.** On short windows, run R7 with K large enough that **no trim happens**, and with H large. The result is
  then an exact suffix-partial optimum (up to the ten-slot merge, which can be disabled by widening the key). If that
  optimum is < 294, reconstruct the argmin path. With no pools or far states it is a real reservation path, which
  expands to a feasible suffix plan by r5.
* **Limits.** A better *suffix-partial* plan is not automatically a better global plan. The suffix plan ends in a state
  (slots, excess, credit) that must be compatible with v14's prefix. Checking this needs an offset-preserving splice.
  The incumbent was produced by global search and may trade suffix excess for prefix benefit.
* **Falsification.** Exact window oracle on [n−m, n) for m = 500 to 2000. If the exact partial optimum = v14 partial
  on every window tested, v14 is locally partial-optimal and R2 closes (evidence for UB = OPT). If it is lower, splice
  the argmin's suffix plan onto v14's prefix, keeping v14's assignment of items < a and re-checking capacity of the
  crossing groups, then validate with `validation/check.py`.
* **Continue** if a splice yields a strictly better verified plan, or if exact windows show v14 slack on more than ~10%
  of windows.

## R3: H3 (boundary decomposition): a negative theorem and a certificate format instead

* **Theorem** [thm, short]. Cut the index range at boundaries `b_1 > … > b_k`. Any sum of per-interval lower bounds
  that are valid against all global plans, where each interval minimises over all entry states, is ≤ the global DP with
  full pooling at those boundaries. Proof: the DP with boundary pooling is a min over paths of the sum of interval
  charges, where each interval starts from a pooled state carrying a nonnegative cost. That is ≥ the sum of the
  separate minima with entry cost 0. So **decomposition cannot be stronger than a global DP that uses the same
  resolution inside intervals**. It buys only parallel verification. Adding boundary potentials φ(state) only recovers
  the DP itself.
* **What is useful.** A *checkpointed certificate*: store the retained state tables (key, cost, waste) at checkpoints
  every ~10k indices. Each chunk can then be re-verified independently: replay the chunk from its input table and check
  that its output table is dominated state-by-state. This lets an independent reviewer replay a K=8192 or 32768 run in
  parallel pieces under the 5-minute cap. It also allows a different K per chunk, though the measured per-10k gap
  growth varies only 114 to 328, so the gain from adaptive K is modest.
* **Falsification.** Not a bound route. It is worth building only if R1's full-data scaling run succeeds (it is the
  replay vehicle for that run).
