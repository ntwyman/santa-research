# Lean 4 formalisation of the optimality certificate (A1f, extended by A1g)

Lean `leanprover/lean4:v4.34.0` with Mathlib `v4.34.0` (rev `5ed2965`), reused prebuilt from `~/src/mil`.
**Everything in this directory is sorry-free and axiom-free beyond Lean's standard three**
(`propext`, `Classical.choice`, `Quot.sound`; see `Santa/Axioms.lean`).

## Build

```sh
cd formal
mkdir -p .lake && ln -s ~/src/mil/.lake/packages .lake/packages   # once; reuses the prebuilt Mathlib
lake build                                                         # ~19 s wall on the Mac Studio
lake env lean Santa/Axioms.lean                                    # prints the axioms of the key theorems
```

`lake-manifest.json` is MIL's manifest renamed to `santa`. This means `lake` finds every package at the pinned
revision and never downloads or rebuilds Mathlib. Total Lean CPU for this work was a few minutes.

## What is proved

| File | Theorem | Statement |
|---|---|---|
| `Problem.lean` | `group_max`, `lead_mem_leaders` | The leader-map encoding: every item lies in a group whose leader is its maximum. **Why a leader map:** it is in bijection with partitions into nonempty groups, and it makes `max G` definitional. |
| | `cost_eq` | **F(P) = L·B₀ + Σ_{t<n} B_t** |
| | `volume`, `volume_ceil` | **S_t ≤ W·B_t**, hence **B_t ≥ ⌈S_t/W⌉** |
| | `cost_eq_weighted`, `price_identity` | F(P) = Σ u_t B_t with u₀ = L+1, and **F(P) − F(U) = Σ u_t (e_t − b_t)** |
| `LastReturn.lean` | `h_mono`, `f_mono` | The lookaheads h and f are nondecreasing in excess |
| | `lookahead_h`, `lookahead_f` | **Inequality (2)**: an inside path passes the h test (and the f test if paid). This uses J_j ≤ J_{j+1} + g_j. |
| | `return_arith` | At a **return** (outside at i+1, inside at i): seed price ≤ d_i, and e_i < b_i, or e_i = b_i with C rising or g_i = 1. This uses C_i ≤ C_{i+1} + 1, J ≤ C, g ≤ 1 and u ≥ 1. |
| | **`last_return`** | For every real path: **d₀ ≥ J₀ + 1, or the final table holds a price ≤ d₀**, under the obligations below |
| | `certificate` | Final prices ≥ 0 and J₀ ≥ −1 ⇒ **d₀ ≥ 0** |
| `Instantiate.lean` | `S_succ`, `rise_le_one`, `B_antitone`, `exc_step` | Plan facts: the volume rise is in {0,1} when c ≤ W, and excess falls by at most the rise (`RealPath.e_lb`, `e_nonneg`) |
| | `slack_step` (+ `acc_*`) | **The slack identity 5ΣR + 2c + w = 100e + s is preserved** by every scan move (placement, opening, covered two). The four item kinds' accounting is proved separately. |
| | `e_nonneg_of_slack`, `paid_zero_slack` | e ≥ 0, and **paid at zero slack ⇒ e ≥ 1** (`RealPath.e_lb_paid`) |
| | `seed_clean`, `seed_paid`, `single_room` | Return-seed rooms: clean T/5 = ΣR, paid ⌊(T−1)/5⌋ ≥ ΣR with T > 0. Contents that fit room by room fit into one room of the total size. |
| | `exact_fill_room`, `exact_fill_open` | Capacity core of the exact-fill exchange |
| | `resvSize_eq`, `resvDeliv_ge`, `resv_fits` | Per-group reservation packets: total 5⌈2t/5⌉, they deliver ≥ t, and they fit when 5 divides R and 2t ≤ R |
| | `fifo_cover` | **FIFO covering lemma**: the k-th two goes to a reservation from a group with maximum ≥ its index |
| | `hall_supply` | The supply condition behind `fifo_cover`, derived from any plan |
| | `pressureCeiling_rise` | The pressure ceiling formula satisfies C_i ≤ C_{i+1} + 1 (A ≥ 0, b ≥ 0) |
| `Main.lean` | `RealPath.d_zero` | d₀ = Σ_t u_t (e_t − b_t) for every real path |
| | `optimality_of_path` | A real path with excess ≤ that of a plan P and d₀ ≥ 0 ⇒ **cost U ≤ cost P** |
| | **`optimality`** | **End to end:** under the obligations below, **∀ P, cost U ≤ cost P** |

## A1g additions (items 1 and 2 of the A1f "Next" list)

| File | Theorem | Statement |
|---|---|---|
| `Rooms.lean` | `Choice`, `Step`, `codeSucc` | The certificate's item table; unrestricted legal moves; the moves the search generates: exact fill exclusive, otherwise any room `y ≥ x` or an opening after `mergeOpen` (identity, or a merge of two rooms: `MergeOK`) |
| | `Dom` | **Room-multiset simulation**: A's rooms (real bins) plus `k` deferred openings (virtual bins of 20) hold all of B's rooms; equal credit; same class; `A.e + k = B.e` |
| | `dom_place_real/virtual`, `dom_open`, `dom_covered` | Mimicking any legal move preserves `Dom` |
| | `dom_exact_real/virtual/open` | **The exact-fill exchange** against each kind of move (a deferred opening becomes a virtual bin) |
| | `dom_merge`, `merge_pack`, `dom_seed` | **Dominance skip / full-array merge**, and **single-room return seeds**, preserve `Dom` |
| | **`code_sim`** | If `Dom A B` and B makes any legal move, some **generated** successor of A dominates the result |
| `Bridge.lean` | `CPath`, `Vol`, `CPath.toReal` | Concrete paths (legal steps from the empty start) give `RealPath`s, with every axiom proved (slack identity along the path; e ≥ 0; e_lb; e_lb_paid; class monotone) |
| | `ExpandSem`, `SeedSem` | **Table semantics**, the precise statement of what the search must implement |
| | **`step_obligation`, `seed_obligation`, `start_obligation`** | `H_step`, `H_seed`, `H_start` **proved** relative to that semantics, with `Follows i σ := Dom σ (π.st i)`. The dominance skip is handled by a terminating chain argument on the room count. |
| | `certificate_concrete` | `d₀ ≥ 0` for every concrete path, under the table semantics |
| `Convert.lean` | `types`, `RL`, `Dp`, `kb` | The **FIFO reservation schedule** of an arbitrary plan: packets per group; leaders in decreasing order; purchases by cut i = least prefix whose deliveries cover the twos at ≥ i |
| | `supply_ge`, `bought_ge` | Supply ≥ demand, and **bought reservations belong to groups with maximum ≥ i** (prefix split plus `hall_supply`) |
| | `group_fits`, `used_le` | Each group's ordinary units plus its reservation units fit in 20 |
| | `step_ord`, `step_covered`, `step_buy`, `step_all` | Each scan step of the closed-form path is a legal `Step` |
| | **`planPath`, `planPath_exc`** | **Conversion theorem:** for every plan P there is a concrete reservation path with **e_t(π) ≤ e_t(P)** at every cut |
| | `vol_canonical` | Volume data (s_n = 0, slack recursion, 0 ≤ s < 100) for W = 100 |
| `Final.lean` | **`optimality_canonical`** | **End to end:** for a canonical instance (`Canon`, W = 100) and incumbent U, the table semantics + ceiling data facts + reported final values ⇒ **∀ P, cost U ≤ cost P** |

`optimality_canonical` no longer assumes the conversion (`hconv`), the `Follows` semantics, or `H_step`, `H_seed`,
`H_start`. Its remaining hypotheses are listed below.

## What is assumed: the hypotheses of `Santa.optimality_canonical`

1. **Instance:** `Canon I` (every size is 2 or a positive multiple of 5 that is ≤ 100), `W = 100`, `n > 0`.
2. **Ceiling data `D`:** `n`, `u` (= L+1 at 0, 1 elsewhere), `b = exc U`, `r` (rises), `zs` (zero slack) match the
   instance. `J ≤ C`; `J_j ≤ J_{j+1} + g_j`; `g ≤ 1`; `C_j ≤ C_{j+1} + 1` (proved for the pressure formula by
   `pressureCeiling_rise`).
3. **Table semantics of the run** (`Gen i` = generated pairs, `T i` = retained pairs at cut i):
   * `ExpandSem`: every retained key either has **all** its `codeSucc` successors in `Gen i` at the charged price, or
     is skipped because a retained key of no higher price, with equal e, c and w, has two of its rooms merged;
   * `SeedSem`: the clean and paid single-room return seeds, at the stated prices, for every return-range excess and
     every credit c ≤ 4;
   * the empty key at price 0 is in `T n`;
   * `hK`: a generated pair passing the `h` test (and the `f` test if paid) is retained at no higher price.
4. **Reported values:** all final prices ≥ 0 and J₀ ≥ −1 (the run reports M = 0 and J₀ = 0).

## The remaining gap between the Lean theorem and the C++ run

* **That `road.cpp` implements the table semantics (3)** at all 300,000 cuts. This is implementation trust, covered
  by the independent reimplementation; Lean does not execute or read the run. Known representation differences that
  a checker or reviewer must bridge:
  - (a) **Zero rooms.** Lean keys keep rooms of size 0 (e.g. after an exact fill); the C++ omits them. The bridge is
    a short lemma, *not formalised*: a 0-capacity bin can hold only 0-rooms, so dropping it preserves `Dom` as long
    as another bin exists.
  - (b) The C++ `dominated()` compares keys within the same (e, c) layer. Lean's skip clause also requires equal w,
    which holds because w is determined by the key through the slack identity. Lean seeds now carry exactly that
    implied waste (0 for clean, T − 5v for paid).
  - (c) The C++ merges the **two smallest** rooms before an opening when the array is full. This is an instance of
    `MergeOK`.
  - (d) The C++ applies the h test during expansion, skipping a state whose non-opening successor already fails;
    by monotonicity of h this is equivalent to `hK`. Its `after`/`extra` arrays must equal Lean's `h`/`f` for the
    run's `D`.
  - (e) **Zero omissions** (no transition dropped by the width or excess caps) are required for `ExpandSem` to
    hold.
* **Data:** that `D` and the instance are built from `data/santas_list_capacities.json` and `data/ub_a2b.json`, and
  that the reported final values are as stated.
* **Arithmetic:** Lean uses ℤ; the C++ uses int64 (range argument in `certificate.md`).

## Notes

* Lean caught an accounting error in my first draft of the scan move. I had written the credit/waste accounting
  backwards; it is fixed to 5x + 2c + w = a + 2c′ + w′, and the per-kind lemmas `acc_*` now state the exact
  certificate table. This is the kind of slip formalisation is for.
* Plan feasibility in `Problem.lean` is general: any `n`, `W`, `L` and sizes. The canonical alphabet is used only in
  `Instantiate.lean`, through the unit of five, packets and credits.
