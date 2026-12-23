# Lean 4 formalisation of the optimality certificate (A1f)

Lean `leanprover/lean4:v4.34.0` with Mathlib `v4.34.0` (rev `5ed2965`), reused prebuilt from `~/src/mil`.
**Everything in this directory is sorry-free and axiom-free beyond Lean's standard three**
(`propext`, `Classical.choice`, `Quot.sound`; see `Santa/Axioms.lean`).

## Build

```sh
cd formal
mkdir -p .lake && ln -s ~/src/mil/.lake/packages .lake/packages   # once; reuses the prebuilt Mathlib
lake build                                                         # ~13 s wall on the Mac Studio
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

## What is assumed: the hypotheses of `Santa.optimality`

These are exactly what the C++ run and the conversion must satisfy. Each is stated as a hypothesis, not an axiom.

1. **Data facts:** `hu1` (u ≥ 1), `hJC` (J ≤ C), `hJg` (J_j ≤ J_{j+1} + g_j), `hg1` (g ≤ 1), `hCrise` (proved for
   the pressure formula by `pressureCeiling_rise`), `hJ0` (J₀ ≥ −1; the run reports J₀ = 0), and `hfinal` (all final
   prices ≥ 0; the run reports M = 0).
2. **Conversion (`cert`, first component).** For every plan P there is a real path π (the reservation path) with
   e_t(π) ≤ e_t(P). π must satisfy the `RealPath` axioms: price recursion, e ≥ 0, `e_lb`, `e_lb_paid` and
   `paid_mono`.
   *Proved ingredients:* `exc_step`, `slack_step`, `paid_zero_slack`, the packet lemmas, `fifo_cover` and
   `hall_supply`.
   *Not formalised:* constructing π from P (the FIFO reassignment of twos and the reopening of groups) and the proof
   that its suffix counts satisfy B_t(π) ≤ B_t(P).
3. **`H_start`.** The empty key with price 0 is in the cut-n table.
4. **`H_seed`.** For each return-range excess, the implementation inserts a seed at the class-specific price
   `seedBase + 1 + u_i(e_i − b_i)`, whose single room "follows" π. Proved here: the seed room is ≥ π's total room
   (`seed_clean`, `seed_paid`), and the excess range and price arithmetic (`return_arith`).
5. **`H_step`.** Expansion, including dominance skipping, exact-fill exclusivity and the two-smallest merge, keeps a
   successor that follows π with excess ≤ e_i(π), the same class, and price ≤ p + charge. Proved here: only the
   capacity cores (`exact_fill_*`, `single_room`). *Not formalised:* the continuation-level exchange argument (a
   deferred opening lowers excess) and the room-multiset semantics of `Follows`.
6. **`H_keep`.** A generated pair that passes `p + h_i(e) ≤ A` (and `p + f_i(e) ≤ J_i` if paid) is retained at no
   higher price. This holds for key minimisation and for the paid rank cutoff, since every kept score is ≤ J_i.

The predicate `Follows` is abstract. The theorem holds for *any* choice, but obligations 3–6 are only meaningful for
the intended one: "the key's rooms can carry π's remaining contents".

## The gap between the Lean theorem and the C++ run

* **Implementation trust (covered separately by an independent reimplementation).** That `road.cpp` really
  satisfies obligations 3–6 at every one of the 300,000 cuts: correct `after`/`extra` arrays (these equal `h`/`f`
  with u₀ = 4 and the realized C, J, g); zero omitted width/excess transitions; hashing; checkpoint continuity;
  64-bit range. Lean works in unbounded ℤ.
* **Mathematical pieces not yet in Lean.**
  - (i) The reservation-path construction and B_t(π) ≤ B_t(P) (obligation 2). Its combinatorial core (FIFO, Hall,
    packets) is proved.
  - (ii) The exchange and dominance arguments at the level of continuations, and the room-multiset semantics of
    `Follows` (obligations 4–5 beyond their arithmetic).
  - (iii) The key encoding (23 five-bit slots plus one 13-bit large slot) is implementation, not mathematics.
* **Data.** That `D` is built from the canonical sizes and `data/ub_a2b.json`, and that the final table and J₀ are
  as reported. Lean does not read the 300k data or replay the run.

## Notes

* Lean caught an accounting error in my first draft of the scan move. I had written the credit/waste accounting
  backwards; it is fixed to 5x + 2c + w = a + 2c′ + w′, and the per-kind lemmas `acc_*` now state the exact
  certificate table. This is the kind of slip formalisation is for.
* Plan feasibility in `Problem.lean` is general: any `n`, `W`, `L` and sizes. The canonical alphabet is used only in
  `Instantiate.lean`, through the unit of five, packets and credits.
