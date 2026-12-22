# H5 — proof obligations for the weighted reservation DP (for independent reviewers)

Status: **open; NOT proved by the author.** Author: A3 (claude-opus-5-5), branch `a3b-hybrid`.
Engine: `tools/hybrid/wlevels.cpp` (sha256 `5cf72753…22ee`), a copy of santai
`solvers/experiments/math/r7/levels.cpp` @ `7faa387` (sha256 `5a152283…5f480`, kept verbatim as
`tools/hybrid/levels_orig.cpp`). `diff levels_orig.cpp wlevels.cpp` shows the full change.

## Claim W
Canonical alphabet (sizes 2 or positive multiples of 5, ≤ 100), W = 100. For integer weights σ_t ≥ 0 with
Σσ ≤ 2^58, and any (K, H, C) accepted by the engine, the output of `wlevels K H C` on input
`n c_0..c_{n−1} σ_0..σ_{n−1}` is ≤ min_P Σ_t σ_t B_t(P), B_t = #groups of P with max index ≥ t.
With σ = (L+1, 1, …, 1) = (4,1,…,1) this is exactly R7's claim (F = L·B_0 + Σ_t B_t).

Hybrid use (F5 extension, `tools/lpcert/check_hybrid.py`): F(P) = Σ_g rc_g + Σπ + Σ_t σ_t B_t(P), so
F ≥ Σπ + Σ_m min(0, rc*_m) + DP_σ. Given Claim W, this composition needs only σ ≥ 0 and the same σ vector in
ν and in the DP. Weight-free otherwise (the two minimisations are relaxed independently).

## What changed in the code (charge accounting only)
| original | weighted |
|---|---|
| per-position multiplier `u = i ? 1 : 4` | `u = σ_i` |
| `base += i + 4` at each volume rise (= Σ_t r_t + 3 r_0) | `base += σ_i · r_i` at every i (= Σ_t σ_t r_t) |
| `int` costs, INF = 10^9 | `int64` costs, INF = 2^62; result `int128` |
Every charge site (`v + t*u`, `v + (t+1)*u`, `charge*u`, `(threshold−1)*u`) is untouched apart from `u`.
States, keys, transitions, slot merging, trimming and the far aggregate are byte-identical.

## Step-by-step: which steps of the R7 argument depend on the weights

References: santai `research/lead/r5/reservations.md` (R5), `research/lead/round6.md` (R6),
`research/math/force.md` (FX), `research/math/r7/README.md` (R7).

Write Σσ_t B_t = Σσ_t r_t + Σσ_t x_t with integer excess x_t = B_t − r_t ≥ 0. The DP charges a per-position
"level" ℓ_i times σ_i; the inductive invariant (FX, "witness invariant") must become:

> (INV-σ) after scanning positions ≥ i there is a retained DP state and a feasible future plan such that
> [past DP charge] + Σ_{s<i} σ_s · x_s(plan) ≤ Σ_t σ_t x_t(P*) for a fixed partition P* (e.g. a σ-optimal one).

| # | Step (source) | Weight-dependent? | Why it should still hold for σ ≥ 0 | What a reviewer must check |
|---|---|---|---|---|
| 1 | Suffix identity, base term (R5 "Use the suffix identity") | No (algebra) | Σ_g ν_{max g} = Σ_t σ_t B_t for any σ | `base` equals Σσ_t r_t with r_t = ⌈S_t/100⌉ (sizes > 0 so r_t ≥ 1) |
| 2 | Reservation equivalence: real partition → reservation path (R5 "Conversely…") | Only through monotonicity | R5 states "the number of groups opened **at every suffix** can only decrease": pointwise B'_t ≤ B_t, so Σσ B' ≤ Σσ B for σ ≥ 0 | That the R5 argument really gives the pointwise statement for every t (not only the total, and not only for unit-weight optima). Fails for any σ_t < 0. |
| 3 | Starting point of the induction ("start with an optimal real partition", FX) | Yes, the choice of P* | Use a σ-optimal P* (or any P); nothing in the induction uses optimality under the unit objective | That no step invokes "P* is optimal for F" (e.g. to exclude a move); I found none |
| 4 | Exact-fill exchange (FX) | Only through monotonicity | FX: "the number of bins counted at every future suffix (including this step) can only decrease or stay unchanged": pointwise, so the weighted future cost does not increase | That the exchange is pointwise also when an opening is *delayed* (moved to a lower index): B drops on an interval and rises nowhere |
| 5 | Charge at a tracked level (R5 "Charge destination e once, or four times at index zero") | Yes: multiplier | Tracked destination level t is the witness's actual excess at i, so σ_i·t = σ_i·x_i (equality). The special "×4 at index 0" becomes ×σ_0 | That on every witness-following transition the destination level equals the witness excess (openings +1, rise −1) |
| 6 | Far aggregate entry and stay (R7: "Charge C at entry or on staying, never exceeding actual e") | Yes: needs σ_i ≥ 0 | C ≤ H ≤ x_i while the witness is in far, so C·σ_i ≤ x_i·σ_i | That the witness never *stays* in far when its actual excess is H−1. In the code a far state on a rise both stays (charge C) and exits (charge H−1); with C = H = 4 the stay path would overcharge an e = H−1 witness, so the proof must route such a witness through the exit. Check the exit capacity condition `slack + 100(H−1) ≥ 2·credit + w` always holds for the witness (weight-free) |
| 7 | Far exit to level H−1 with fully pooled slot (R6/R7) | Multiplier only | Charge (H−1)σ_i equals witness excess | As 5 |
| 8 | Far aggregate keeps min cost and min waste per credit independently (fictitious state) (R6, R7) | Through future charges | All future charges from far are C·σ_s per step (≤ witness) or exit charges; neither depends on which history supplied the minimum | That the argument "no future plan must have belonged to the cheapest history" uses only σ ≥ 0, not σ = 1 |
| 9 | Identical keys: keep min cost (and min waste, equal by congruence) (`Layer::put`; R7 "At identical keys weight equality fixes w") | No | Same key ⇒ same level and capacity ⇒ same set of future plans with identical future charges (future charges depend only on future levels) | That "future cost depends only on key + plan" holds; with σ weights it is Σ_{s<i} σ_s ℓ_s along the plan, still history-independent |
| 10 | Ten-slot merge (R5) | No | Merging residuals admits every former assignment; levels unchanged | — |
| 11 | **Trimming** (R6/R7 "keep all states cheaper than the K-th cost … pool the rest per credit to min cost, min waste, one slot") | **Selection is σ-dependent; validity should not be** | Ranking now uses σ-weighted history cost, so *which* states are pooled changes. The validity argument for a pooled state is per discarded state: pooled cost ≤ its cost (min), pooled slot capacity ≥ its residual sum (min waste), same level e, so its future plan fits with identical future levels and identical σ-weighted future charges. Nothing requires discarded states to be more expensive than kept ones, so any selection rule is valid | (a) that no part of the R6/R7 proof uses a property of the *kept* set (e.g. "the cheapest history survives") rather than of each discarded state; (b) the assertion `slack ≥ 2r + waste` at the pool is weight-free; (c) with many zero weights many states tie at the cut — `nth_element` tie order is implementation-defined, so the *value* can depend on the standard library (strength/reproducibility, not validity). Record binary hashes. |
| 12 | Terminal minimum over all layers and far (code) | No | min over relaxed endpoints | — |
| 13 | Arithmetic | Yes (range) | Each transition adds ℓ·σ_i with ℓ ≤ H ≤ 5 once per position, so every state cost ≤ 5Σσ ≤ 5·2^58 < 2^61 < INF = 2^62; additions near INF never happen because only real costs are extended; base ≤ Σσ·max r < 2^58·3·10^5 < 2^77 in int128. The engine rejects inputs with Σσ > 2^58 | Confirm no `int` remains on a cost path (`waste` stays `int`, bounded by n as in the original) |

Where it could fail (things I could not rule out myself):
- If any of R5/R6/FX's exchange steps is in fact only a *total* count inequality (Σ_t B'_t ≤ Σ_t B_t) rather than
  pointwise, weights break it. The texts say "at every suffix", which I take as pointwise; reviewers should
  re-derive.
- Step 6's routing of a witness at actual excess H−1 after a rise, which matters only when C = H (the (4,4)
  setting). With unit weights it is already needed for R7; weights do not change it, but σ_i·C vs σ_i·(H−1)
  makes the overcharge visible wherever σ_i is large.
- Negative weights are not covered by anything above (steps 2, 4, 6 fail). The engine and checker reject them.

## Empirical evidence (not a proof)
- σ = (4,1,…,1) reproduces 941 (sample) and 115,237 (1k) exactly; the weighted engine with default and
  explicit unit weights equals the original binary on all 3,600 unit-weight oracle runs.
- 18,000 weighted comparisons (A2's 600-case suite × weights {unit, random 0..5, sparse 70% zeros, big up to
  5·2^24, single spike} × (K,H,C) ∈ {(1,4,4),(2,4,4),(4,4,4),(2048,4,4),(2,3,3),(2,5,5)}) against a weighted copy
  of A2's exact subset DP (cross-checked by a second enumeration for n ≤ 8): **zero cases above the weighted
  optimum.** Small exact tests cannot prove Claim W.
