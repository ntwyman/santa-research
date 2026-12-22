# A1 · Framing from first principles

Author: A1 (theory). Sources: `start_here.md` §2, canonical data (sha256 1cd1b759…778f), v14 (92bcaac9…6a25).
Evidence labels: **[thm]** = short proof given here (author-checked only, needs independent review), **[verified]** = exact
integer computation on the canonical data, **[empirical]**, **[conj]**.

## 1. Definitions

Items `0..n-1`, sizes `c_i ∈ (0, W]`, capacity `W`, fixed cost `L ≥ 0`. A plan is a partition into groups `g` with
`Σ_{i∈g} c_i ≤ W`; cost `F = Σ_g (L+1+max g)`. Write `m(i)` for the leader (max index) of the group containing `i`,
`O = {max g}` the leader set, `S_t = Σ_{i≥t} c_i`, `V_t = ⌈S_t/W⌉`, `s_t = W·V_t − S_t ∈ [0, W)` (volume slack),
`B_t = |O ∩ [t,n)|` and `x_t = B_t − V_t` (excess). `u_0 = L+1`, `u_t = 1` for `t ≥ 1`.

## 2. Identities

**(I1) Suffix-count identity** [thm]. `F = L·B_0 + Σ_t B_t`, hence `F = LB_vol + Σ_t u_t x_t` with
`LB_vol = L·V_0 + Σ_t V_t`. Each group with leader `h` is counted in `B_0..B_h`.

**(I2) The excess is a ±1 walk** [thm]. With `ρ_t = [V_t > V_{t+1}]` (a *rise*) and `o_t = [t ∈ O]`,
`x_t = x_{t+1} + o_t − ρ_t`, `x_n = 0`. Because `c_t ≤ W`, `ρ_t ∈ {0,1}`; each index leads at most one group, so
`o_t ∈ {0,1}`. So a plan's cost depends only on its leader set `O`, and the problem is:
choose `O` minimising `Σ_{o∈O}(L+1+o)` subject to **O being feasible**, meaning some assignment sends each item `i` to a
leader `o ≥ i`, with each leader in its own group and every load ≤ W. `LB_vol` is the value at `O = R` (the rise set),
the walk that never leaves 0.

**(I3) Fractional feasibility** [thm]. If non-leader items could be split, `O` would be feasible exactly when
`W·|O∩[t,n)| ≥ S_t` for every `t`. Proof: scan in descending order. A leader opens a fresh bin, and `c_o ≤ W` fits.
Every other item fills whatever residual exists, splitting across bins as needed; the residual total is
`W·B_t − S_t ≥ 0`. **Corollary:** all excess comes from the indivisibility of items when they are packed into the nested
family of bins `{g : max g ≥ t}`. Per-suffix integrality alone is not the source: bin-packing the suffix by itself adds
0 (GRAVEYARD G1). The excess comes from the *coupling*. Item `t` must fit into the residual of one bin that is already
open, and bins keep their contents.

**(I4) Lift–waste identity** [thm; verified on v14]. Let `D = Σ_i c_i (m(i) − i)` (size-weighted distance from each
item down to its leader) and `Ω = Σ_g ω_g (1 + max g)`, where `ω_g = W − load(g)`. Then

```
W·Σ_t B_t = Σ_t S_t + D + Ω,        F − LB_vol = L·x_0 + (D + Ω − Σ_t s_t)/W .
```

Proof: `W(1+max g) = Σ_{i∈g} c_i (1+max g) + ω_g(1+max g)`, and `c_i(1+m(i)) = c_i(i+1) + c_i(m(i)−i)`. On v14
[verified]: `D = 19,623,532`, `Ω = 1,154`, `Σ s_t = 14,861,686`, giving `F − LB_vol = 47,630` exactly. Reading: the volume
bound already credits `Σ s_t / W ≈ 148,617` minutes of rounding. A plan's excess is the amount by which the "lift"
`D + Ω` exceeds that credit. This is also why a plain set-partitioning LP need not reach `LB_vol` (routes.md §R0): the LP
has no reason to earn the rounding credit `Σ s_t`.

## 3. What excess means structurally; where `x_t > 0` can be forced

* The walk goes up (+1) when a leader opens **without** a rise. In optimal plans this happens when the incoming item
  does not fit in any open residual even though the total residual `s_{t+1} + W x_{t+1}` would hold it (fragmentation),
  or when an early opening buys a better residual configuration for later. It goes down (−1) at a rise where the item
  is absorbed by an existing residual.
* `x_t = 0` and no rise means the item must fit into the residual of a single open bin, where all residuals together
  total `s_{t+1} < W`. **Forced excess at `t` = every configuration of residuals reachable at `t+1` at zero excess has
  largest residual `< c_t ≤ s_{t+1}`.** This is a statement about **all** reachable histories, not about one witness. That
  is exactly why it needs a DP over residual multisets (R7) and cannot be read off one plan.
* v14 profile [verified]: `x_0 = 0`, `max x_t = 3`; histogram `x=0: 253,682`, `1: 45,044`, `2: 1,236`, `3: 38`. There are
  26,255 maximal episodes with `x>0`, of which 17,443 have length 1 (cost 1) and 5,279 have length 2. Total final waste
  is 62 lb: 68,239 groups are exactly full, 7 have 1 lb free and one has 55 lb free. v14 uses `V_0 = 68,247` groups.
* Instance facts [verified] that the inherited proofs **do not use**: `c_i ∈ {2,5,10,…,45}`, so **max size 45 < W/2**.
  Each size class has about 30,000 items (2: 29,669). There are 5,000 runs of ≥ 10 identical consecutive items.
  Because every item is ≤ 45, any residual ≥ 45 accepts any single item, and every bin holds at least two items unless
  it is a leftover.

## 4. Exactly which properties the inherited proofs use

| Property | Where used | Needed for |
|---|---|---|
| `0 < c_i ≤ W` | I1, rise ∈ {0,1}, `t = e − rise` | one rise per index; nonempty suffix ⇒ `V_t ≥ 1` automatically |
| `L ≥ 0` (here 3) | I1 lower bound; `u_0 = L+1 = 4` multiplier | index-0 weight in the DP |
| every size other than 2 is a multiple of 5, and `5 \| W` | reservation exchange (r5) | residual after ordinary items ≡ 0 mod 5, so the 5/10-lb reservation `5⌈2t/5⌉` fits; slots stored in 5-lb units |
| arithmetic of 2: `5 = 2·2+1`, `10 = 5·2` | credits `r ∈ {0..4}`, waste `w` = number of 5-lb reservations | slack equation `5Σslots + 2r + w = s + 100e` (exact) |
| `W/5 = 20` | new bin = slot `20 − x` | 7-bit slots; tracked sum ≤ ⌊(99+100(H−1))/5⌋ ≤ 99 |
| order of indices | reverse scan; leader = first placement | everything |
| **not used** | max size 45, runs of ten, size distribution, the value 3 beyond `u_0` | — |

The exact-fill exchange (force.md) and the ten-slot merge hold for arbitrary sizes. Only the reservation layer is
specific to this alphabet.
