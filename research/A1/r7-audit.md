# A1 · Audit of the inherited Round 7 reservation lower bound (H0)

Sources read: santai@7faa387 `research/lead/r5/reservations.md`, `research/lead/round6.md`,
`research/math/r7/README.md`, `research/math/force.md`, `solvers/experiments/math/r7/levels.cpp`
(copied to `research/A1/code/levels_orig.cpp`, sha256 5a152283…f480). I reasoned from the spec and the proof text. The
code was checked line by line against the text. **Verdict: I found no soundness gap.** Every relaxation step preserves
a dominating representative of an arbitrary optimal plan. The argument is spread over four documents, and the
aggregate (e ≥ H) part is stated informally. Below is one consolidated invariant under which every step can be checked.
Author-only audit, so it needs independent review.

## Consolidated invariant (my formulation)

Fix any optimal plan `P*` and convert it to a reservation path (r5, "Conversely…"). That conversion is a statement about
**every** partition, and it does not raise any `B_t`. Scan `i = n−1 … 0`. After processing index `i`, the claim
**Inv(i)** is that there is a *virtual witness* `(σ, Π)` such that:

1. `σ` is either (a) a **retained tracked state** at level `e < H`, with credit `r`, waste `w`, slot multiset `Σ` and cost
   `cost_σ`; or (b) a **virtual far configuration**: real excess `e* ≥ H`, some slot multiset `Σ*`, credit `r`, waste `w*`,
   and charged cost `cost*`, with `far[r].cost ≤ cost*` and `far[r].waste ≤ w*` (componentwise; the two minima may come
   from different histories).
2. The slack equation holds with equality: `5·ΣΣ + 2r + w = s_i + 100e` (respectively with `Σ*, w*, e*`).
3. `Π` is a future plan: it assigns every item `< i`, including the reservation choice at each uncovered 2, to a slot of `σ`
   (within the slot's capacity, counting slot contents only by their total) or to bins opened later.
4. `cost_σ + Φ(Π) ≤ OPT − LB_vol`, where `Φ(Π) = Σ_{t<i} u_t·x_t(Π)` is evaluated along the walk that `Π` induces from
   level `e`.

Inv(n) holds trivially. At the end `Π` is empty, so `min cost ≤ OPT − LB_vol`. The virtual witness is **not** the real
plan. Each step below may replace it by any retained state whose slots can absorb `Π`. This is why combining "cheapest
cost" and "least waste" from different histories is legitimate: the virtual witness *becomes* the combined state, and
from then on it is treated exactly like a real state.

## Step-by-step

| Step | Invariant used | Preserves a dominating representative of every witness? | Notes / gaps |
|---|---|---|---|
| Reservation exchange (r5) | partition → path with each reservation placed no higher than its group's leader; FIFO list argument | **Yes** (for all partitions) | Only the partition→path direction is needed for an LB. The FIFO argument is correct: when a new reservation is needed at `i`, all earlier ones are used up exactly, and the deliveries from groups with leader ≥ i are ≥ #twos ≥ i. |
| Slack equation | checked per transition: ordinary placement (−c both sides), opening (+100−c), exact fill, covered 2 (−2/−2), 5-lb (−5+2+1 = −2), 10-lb (−10+8 = −2), merge (sum kept) | **Yes**, equality | It is an *equality* for real paths (w = number of 5-lb reservations) and for every retained state. `s − 2r − w ≡ 0 (mod 5)` for every state at a given index, which justifies integer division in pools and exits and makes `put()`'s `min(waste)` at identical keys vacuous (equal keys ⇒ equal w). |
| Exact-fill exchange (force.md) | if slot `X = x` and Π puts item `x` elsewhere (slot Y or a new bin), swap: item → X, X's future contents (≤ x) → item's old place | **Yes**. It modifies Π only; Φ weakly decreases (openings are delayed or removed) | Valid for pooled/merged (fictitious) slots, because only totals matter. Applied only when `t = e − rise ≥ 0` (inside `if(t>=0)` in the code), which it must be: when t < 0 the witness has to open. Exclusivity also suppresses the opening branch and therefore far entry; this is consistent because the exchanged Π does not open. The reservation choice (5 vs 10 lb) stays free, and the exchange applies within each choice. |
| Covered 2 | `assert(t ≥ 0)`: r ≥ 1 ⇒ s + 100e ≥ 2 ⇒ no rise when e = 0 | Yes | — |
| Ten-slot merge (`add`) | merge the two smallest slots when an 11th is needed | **Yes** (any merge is a relaxation) | Code checked: `x ≤ second` merges x with the last slot, otherwise merges the last two and inserts x. |
| Trim / pool | keep cost < cut (cut = K-th cost); per credit the pooled slot is `(s+100e−2r−min w)/5` at cost `min cost` | **Yes**: every discarded `(c,w,Σ)` has `c ≥ pooled cost`, `w ≥ min w`, so `ΣΣ ≤` pooled slot, and Π fits into one slot | This is the cross-history combination. It is sound for the reason given above. **Measured to be harmless as an information loss**: replacing it with the exact Pareto frontier of (cost, w) changes the bound by 0 to +3 on the 2k and 10k windows (E-A1-01). |
| Aggregate entry | walk is ±1, so e = H is reached only from H−1 by an opening without a rise; charge C ≤ H | **Yes** (virtual far witness created from the tracked σ) | — |
| Aggregate stay | charge C·u ≤ e*·u for real excess e* ≥ H; both reservation choices advanced; componentwise minima per credit | **Yes**: the bound `far[r] ≤ (cost*, w*)` is preserved because min commutes with the deterministic (r, w) updates | No feasibility test is needed, because Π's feasibility is carried by the virtual Σ*. |
| Aggregate exit | the witness leaves only when e* = H, a rise occurs and there is no opening. The code allows an exit on **every** rise (a superset); the slot is `(s+100(H−1)−2r−far.w)/5 ≥ ΣΣ*` because `far.w ≤ w*`. Exit charge (H−1)·u equals the true charge | **Yes**. The exit does not depend on which history produced either minimum | The nonnegativity check is implied for a true witness, so excluding negative capacity is safe. |
| Index-0 multiplier | every destination charge at i = 0 (tracked t·4, stay C·4, exit (H−1)·4) and `base += i+1+L` per rise | **Yes** | `L·V_0 + Σ V_t = Σ_{rises at i}(i+1+L)`. |
| Arithmetic | 7-bit slots with tracked sum ≤ 79 (H=4); costs as int32 ≤ ~5(n+3); base as int64 | OK | The hash table has 64(K+8) cells against at most 22(K+4)+16 inserts. Overflow would hang the program, not corrupt the bound. |

## Concerns, severity-ranked

1. **(Medium, presentation)** The proof is never stated as a single invariant, and the far part ("in far keep a
   witness… even though the code stores only the minimum") is informal. The invariant above closes this. An independent
   reviewer should check it rather than the four prose fragments.
2. **(Low)** r5 and r6 phrase the induction as "follow a feasible future plan for an optimum". That is sufficient for an
   LB because the plan is an *arbitrary* optimum. The things that must hold for all histories (pooling, aggregate
   minima) are handled by redefining the virtual witness, not by an argument about one particular history. I found no
   step that is argued about one witness only where all histories are needed.
3. **(Low, reproducibility)** `trim` appends pooled states without deduplicating them against kept keys. This is benign.
   The test `assert(slack>=2*r+waste)` is a real check only when the build has no `-DNDEBUG`. Exit feasibility is tested
   explicitly.
4. **(Info, process hazard found while testing)** A trim variant of mine that silently dropped kept states (a bug)
   produced a spectacular "gain": +38 on the 1k prefix and a last-2k partial gap of 4 instead of 27. It still passed the
   check `LB ≤ v14` at all 20 checkpoints. **That check is far too weak to detect unsound pruning.** Gate changes to the
   DP must be run against exact small-instance oracles (A2). This is a useful adversarial fixture.

## Independent replay (E-A1-01)

My instrumented copy has unchanged transitions and reproduces **10,245,617,457** on the full data at K=2048, H=C=4
(189 CPU-s, 2-CPU container). At all 600 checkpoints `a` (every 500 indices) the partial minimum
`min_σ cost_σ ≤ Σ_{t≥a} u_t x_t(v14)` holds. Inv can be run with any plan P in place of `P*`, and it can be refined to two parts: `cost_σ ≤ Σ_{t≥i} u_t x_t(P)` and
`Φ(Π) ≤ Σ_{t<i} u_t x_t(P)`. The refinement holds because each step charges at most the witness's current excess, and
exchanges only lower later counts. So the partial minimum is a valid lower bound on `Σ_{t≥a} u_t x_t(P)` for **every**
plan P, and v14 must dominate it. No violations were found. This is a consistency check, not a proof (see
concern 4).
