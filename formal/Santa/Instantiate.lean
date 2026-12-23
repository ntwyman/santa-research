/-
Stage 3 · Instantiating the abstract obligations for the canonical problem (as far as done here).

Proved (sorry-free):
* (a) Plan facts feeding `RealPath`: suffix volume step `S_j = S_{j+1} + c_j`, rises `0 ≤ V_j − V_{j+1} ≤ 1` when `c_j ≤ W`,
  `B` antitone, hence excess falls by at most the rise and stays `≥ 0` (`e_nonneg`, `e_lb`).
* (b) Slack identity (1) `5ΣR + 2c + w = 100e + s` is preserved by every reservation-scan move, with the four item
  kinds' accounting; consequences `e ≥ 0` and "paid at zero slack ⇒ e ≥ 1" (`e_lb_paid`).
* (c) Return-seed rooms: clean seed `T/5 = ΣR` exactly, paid seed `⌊(T−1)/5⌋ ≥ ΣR`; single-room capacity.
* (d) Exact-fill exchange, capacity core.
* (e) Reservation conversion: per-group packet arithmetic, FIFO covering lemma, and the Hall supply condition from a plan.
Not formalised here (see `formal/README.md`): assembling (e) into a full path transformation with `B_t` non-increase,
and the continuation-level statements of exact fill / dominance (`H_step`), seeds (`H_seed`), and `H_keep`.
-/
import Santa.Problem

open Finset

namespace Santa

/-! ## (a) Plan facts -/

section PlanFacts
variable {I : Inst}

theorem S_succ {j : ℕ} (hj : j < I.n) : S I j = S I (j + 1) + I.c j := by
  unfold S
  have : (range I.n).filter (fun i => j ≤ i) = insert j ((range I.n).filter (fun i => j + 1 ≤ i)) := by
    ext i; simp only [mem_filter, mem_range, mem_insert]
    constructor
    · intro h; omega
    · intro h; omega
  rw [this, sum_insert (by simp), add_comm]

theorem S_antitone {j : ℕ} (hj : j < I.n) : S I (j + 1) ≤ S I j := by
  rw [S_succ hj]; omega

/-- Rise bound: one item of size at most `W` raises the volume ceiling by at most one. -/
theorem rise_le_one (hW : 0 < I.W) {j : ℕ} (hj : j < I.n) (hc : I.c j ≤ I.W) :
    V I (j + 1) ≤ V I j ∧ V I j ≤ V I (j + 1) + 1 := by
  unfold V
  constructor
  · exact Nat.div_le_div_right (by have := S_antitone (I := I) hj; omega)
  · rw [S_succ hj]
    calc (S I (j + 1) + I.c j + I.W - 1) / I.W ≤ (S I (j + 1) + I.W - 1 + I.W) / I.W :=
          Nat.div_le_div_right (by omega)
      _ = (S I (j + 1) + I.W - 1) / I.W + 1 := Nat.add_div_right _ hW

theorem B_antitone (P : Plan I) {j : ℕ} : B P (j + 1) ≤ B P j := by
  unfold B; apply card_le_card; intro x hx; simp only [mem_filter] at hx ⊢; exact ⟨hx.1, by omega⟩

/-- Excess of a plan, `e_t = B_t − V_t`, and the rise `r_j = V_j − V_{j+1}` as integers. -/
def exc (P : Plan I) (t : ℕ) : ℤ := (B P t : ℤ) - V I t
def rise (I : Inst) (j : ℕ) : ℤ := (V I j : ℤ) - V I (j + 1)

/-- `RealPath.e_lb` for a plan: `max 0 (e_{j+1} − r_j) ≤ e_j`. -/
theorem exc_step (P : Plan I) (hW : 0 < I.W) (j : ℕ) :
    max 0 (exc P (j + 1) - rise I j) ≤ exc P j := by
  have h1 := B_antitone P (j := j)
  have h2 := excess_nonneg P hW j
  unfold exc rise
  apply max_le <;> omega

end PlanFacts

/-! ## (b) Slack identity for the reservation scan -/

/-- A scan state: excess `e`, outstanding credit `c`, rooms `R` (units of five), pair waste `w`. -/
structure SState where
  e : ℤ
  c : ℕ
  R : Multiset ℕ
  w : ℕ

/-- Equation (1) at a cut with volume slack `s`. -/
def SlackEq (σ : SState) (s : ℤ) : Prop := 5 * (σ.R.sum : ℤ) + 2 * σ.c + σ.w = 100 * σ.e + s

/-- One scan move for an item of size `a` with volume rise `r` (slack `s ↦ s + 100r − a`): the item consumes `x`
room units and changes credit/waste to `c', w'` with accounting `5x + 2c + w = a + 2c' + w'`; it is placed into a
room `y ≥ x`, into a newly opened group (room `20 − x`), or nowhere (`x = 0`, a covered two). -/
inductive Move (r : ℤ) (a : ℕ) : SState → SState → Prop
  | place (σ : SState) (x c' w' y : ℕ) (hy : y ∈ σ.R) (hxy : x ≤ y)
      (acc : (5 * x + 2 * σ.c + σ.w : ℤ) = a + 2 * c' + w') :
      Move r a σ ⟨σ.e - r, c', (y - x) ::ₘ σ.R.erase y, w'⟩
  | openGroup (σ : SState) (x c' w' : ℕ) (hx : x ≤ 20)
      (acc : (5 * x + 2 * σ.c + σ.w : ℤ) = a + 2 * c' + w') :
      Move r a σ ⟨σ.e - r + 1, c', (20 - x) ::ₘ σ.R, w'⟩
  | none (σ : SState) (c' w' : ℕ) (acc : (2 * σ.c + σ.w : ℤ) = a + 2 * c' + w') :
      Move r a σ ⟨σ.e - r, c', σ.R, w'⟩

/-- **Slack identity preserved** by every move. -/
theorem slack_step {r : ℤ} {a : ℕ} {σ σ' : SState} {s : ℤ} (hm : Move r a σ σ') (h : SlackEq σ s) :
    SlackEq σ' (s + 100 * r - a) := by
  unfold SlackEq at *
  cases hm with
  | place x c' w' y hy hxy acc =>
    have hs := Multiset.sum_erase hy
    have key : ((y - x) ::ₘ σ.R.erase y).sum + x = σ.R.sum := by
      rw [Multiset.sum_cons]; omega
    have hz : ((((y - x) ::ₘ σ.R.erase y).sum : ℕ) : ℤ) = (σ.R.sum : ℤ) - x := by omega
    dsimp only
    rw [hz]; linarith
  | openGroup x c' w' hx acc =>
    have key : ((20 - x) ::ₘ σ.R).sum = σ.R.sum + 20 - x := by
      rw [Multiset.sum_cons]; omega
    have hz : ((((20 - x) ::ₘ σ.R).sum : ℕ) : ℤ) = (σ.R.sum : ℤ) + 20 - x := by omega
    dsimp only
    rw [hz]; linarith
  | none c' w' acc => dsimp only; linarith

/-- Accounting of the four item kinds (`5x + 2c + w = a + 2c' + w'`, sizes in pounds):
ordinary item of size `5x` (credit, waste unchanged); covered two (`x = 0`, credit `c ↦ c − 1`);
uncovered two buying a pair (`x = 1`, credit `0 ↦ 1`, waste `+1`); uncovered two buying a packet (`x = 2`, `0 ↦ 4`). -/
theorem acc_ordinary (x c w : ℕ) : (5 * x + 2 * c + w : ℤ) = ((5 * x : ℕ) : ℤ) + 2 * c + w := by push_cast; ring
theorem acc_covered (c w : ℕ) (hc : 0 < c) : (2 * c + w : ℤ) = ((2 : ℕ) : ℤ) + 2 * ((c - 1 : ℕ) : ℤ) + w := by
  have : ((c - 1 : ℕ) : ℤ) = c - 1 := by omega
  rw [this]; push_cast; ring
theorem acc_pair (w : ℕ) : (5 * 1 + 2 * 0 + w : ℤ) = ((2 : ℕ) : ℤ) + 2 * 1 + ((w + 1 : ℕ) : ℤ) := by push_cast; ring
theorem acc_packet (w : ℕ) : (5 * 2 + 2 * 0 + w : ℤ) = ((2 : ℕ) : ℤ) + 2 * 4 + w := by push_cast; ring

/-- Under (1), excess is nonnegative when `s < 100`. -/
theorem e_nonneg_of_slack {σ : SState} {s : ℤ} (h : SlackEq σ s) (hs : s < 100) : 0 ≤ σ.e := by
  unfold SlackEq at h
  have : (0 : ℤ) ≤ 5 * (σ.R.sum : ℤ) + 2 * σ.c + σ.w := by positivity
  omega

/-- **Paid at zero slack ⇒ positive excess** (`RealPath.e_lb_paid`). -/
theorem paid_zero_slack {σ : SState} (h : SlackEq σ 0) (hw : 0 < σ.w) : 1 ≤ σ.e := by
  unfold SlackEq at h
  have : (1 : ℤ) ≤ 5 * (σ.R.sum : ℤ) + 2 * σ.c + σ.w := by
    have : (1 : ℤ) ≤ σ.w := by exact_mod_cast hw
    have : (0 : ℤ) ≤ 5 * (σ.R.sum : ℤ) + 2 * σ.c := by positivity
    linarith
  omega

/-! ## (c) Return seeds -/

/-- Clean seed: with `w = 0`, `T = 100e + s − 2c` is divisible by 5 and `T/5 = ΣR` (one room holds exactly the total). -/
theorem seed_clean {σ : SState} {s : ℤ} (h : SlackEq σ s) (hw : σ.w = 0) :
    5 ∣ (100 * σ.e + s - 2 * σ.c) ∧ (100 * σ.e + s - 2 * σ.c) / 5 = σ.R.sum := by
  unfold SlackEq at h
  rw [hw, Nat.cast_zero, add_zero] at h
  have hT : 100 * σ.e + s - 2 * σ.c = 5 * (σ.R.sum : ℤ) := by linarith
  rw [hT]; exact ⟨dvd_mul_right _ _, by omega⟩

/-- Paid seed: with `w ≥ 1`, the room `⌊(T − 1)/5⌋` is at least the real total room, and `T > 0`. -/
theorem seed_paid {σ : SState} {s : ℤ} (h : SlackEq σ s) (hw : 1 ≤ σ.w) :
    0 < 100 * σ.e + s - 2 * σ.c ∧ (σ.R.sum : ℤ) ≤ (100 * σ.e + s - 2 * σ.c - 1) / 5 := by
  unfold SlackEq at h
  have hw' : (1 : ℤ) ≤ σ.w := by exact_mod_cast hw
  have hR : (0 : ℤ) ≤ σ.R.sum := by positivity
  refine ⟨by linarith, ?_⟩
  apply Int.le_ediv_of_mul_le (by norm_num)
  linarith

/-- Single-room capacity: contents fitting room-by-room fit in one room of the total size. -/
theorem single_room {loads rooms : List ℕ} (h : List.Forall₂ (· ≤ ·) loads rooms) : loads.sum ≤ rooms.sum := by
  induction h with
  | nil => simp
  | cons hab _ ih => simp only [List.sum_cons]; omega

/-! ## (d) Exact-fill exchange: capacity core -/

/-- Moving item `x` into the exact room `X = x`, the old destination `y ≥ x` receives `X`'s planned contents
`LX ≤ x` in addition to its own planned contents `Ly ≤ y − x`: total `≤ y`. -/
theorem exact_fill_room {x y LX Ly : ℕ} (hxy : x ≤ y) (hX : LX ≤ x) (hy : Ly ≤ y - x) : Ly + LX ≤ y := by omega

/-- Same when the item would have opened a new group (room `20 − x`). -/
theorem exact_fill_open {x LX Lo : ℕ} (hx : x ≤ 20) (hX : LX ≤ x) (ho : Lo ≤ 20 - x) : Lo + LX ≤ 20 := by omega

/-! ## (e) Reservation conversion -/

/-- Packet sizes (pounds) for a group with `t` twos: `⌊t/5⌋` packets of 10, plus a pair (5) for remainder 1–2 or
one more packet (10) for remainder 3–4. -/
def resvSize (t : ℕ) : ℕ := 10 * (t / 5) + (if t % 5 = 0 then 0 else if t % 5 ≤ 2 then 5 else 10)

/-- Deliveries (twos covered) by those reservations. -/
def resvDeliv (t : ℕ) : ℕ := 5 * (t / 5) + (if t % 5 = 0 then 0 else if t % 5 ≤ 2 then 2 else 5)

theorem resvSize_eq (t : ℕ) : resvSize t = 5 * ((2 * t + 4) / 5) := by
  unfold resvSize; split_ifs <;> omega

theorem resvDeliv_ge (t : ℕ) : t ≤ resvDeliv t := by
  unfold resvDeliv; split_ifs <;> omega

/-- The reservations fit: if the room left by ordinary items is a multiple of five and holds the `t` twos. -/
theorem resv_fits {t R : ℕ} (h5 : 5 ∣ R) (h2 : 2 * t ≤ R) : resvSize t ≤ R := by
  obtain ⟨k, rfl⟩ := h5
  unfold resvSize; split_ifs <;> omega

/-- **FIFO covering lemma.** Reservations `q = 0,1,…` (sorted by decreasing original group maximum `M q`) deliver
`δ q` twos; `Δ q = Σ_{l<q} δ l`. The `k`-th two (`k ≥ 1`, at index `τ`) is fed to the first reservation `q` with
`k ≤ Δ (q+1)`. If the reservations of groups with maximum `≥ τ` form a prefix of length `Q` whose deliveries cover
`k`, then the chosen reservation belongs to a group with maximum `≥ τ`. -/
theorem fifo_cover (δ M : ℕ → ℕ) (k τ Q : ℕ)
    (hpre : ∀ l < Q, τ ≤ M l) (hcov : k ≤ ∑ l ∈ range Q, δ l) (hk : 1 ≤ k) :
    ∃ hex : ∃ q, k ≤ ∑ l ∈ range (q + 1), δ l, τ ≤ M (Nat.find hex) ∧ Nat.find hex < Q := by
  classical
  have hQ : 0 < Q := by
    rcases Nat.eq_zero_or_pos Q with h | h
    · subst h; simp at hcov; omega
    · exact h
  have hex : ∃ q, k ≤ ∑ l ∈ range (q + 1), δ l := ⟨Q - 1, by rwa [Nat.sub_add_cancel hQ]⟩
  refine ⟨hex, ?_⟩
  have hle : Nat.find hex ≤ Q - 1 := Nat.find_min' hex (by rwa [Nat.sub_add_cancel hQ])
  exact ⟨hpre _ (by omega), by omega⟩

section Hall
variable {I : Inst}

/-- **Hall supply condition from a plan.** If each group `j` receives reservations delivering at least its number of
twos, then the groups with maximum `≥ τ` deliver at least the number of twos with index `≥ τ`. -/
theorem hall_supply (P : Plan I) (τ : ℕ) (δ : ℕ → ℕ)
    (hδ : ∀ j ∈ leaders P, ((group P j).filter (fun i => I.c i = 2)).card ≤ δ j) :
    ((range I.n).filter (fun i => I.c i = 2 ∧ τ ≤ i)).card ≤
      ∑ j ∈ (leaders P).filter (fun j => τ ≤ j), δ j := by
  classical
  set T := (leaders P).filter (fun j => τ ≤ j)
  set A := (range I.n).filter (fun i => I.c i = 2 ∧ τ ≤ i)
  have hmap : ∀ i ∈ A, P.lead i ∈ T := by
    intro i hi
    simp only [A, mem_filter, mem_range] at hi
    simp only [T, mem_filter]
    exact ⟨lead_mem_leaders P hi.1, le_trans hi.2.2 (P.le_lead i hi.1)⟩
  rw [card_eq_sum_ones, ← sum_fiberwise_of_maps_to hmap]
  refine sum_le_sum (fun j hj => ?_)
  have hjl : j ∈ leaders P := (mem_filter.mp hj).1
  refine le_trans ?_ (hδ j hjl)
  rw [← card_eq_sum_ones]
  apply card_le_card
  intro i hi
  simp only [A, group, mem_filter, mem_range] at hi ⊢
  exact ⟨⟨hi.1.1, hi.2⟩, hi.1.2.1⟩

end Hall

end Santa

/-! ## (f) The pressure ceiling satisfies the rise obligation `C_i ≤ C_{i+1} + 1` -/

namespace Santa

/-- Pressure `p_0 = 0`, `p_{i+1} = max(0, p_i + 4 b_i − 1)` (computed in increasing index order). -/
def pressure (b : ℕ → ℤ) : ℕ → ℤ
  | 0 => 0
  | i + 1 => max 0 (pressure b i + 4 * b i - 1)

/-- Clean ceiling `C_0 = 0`, `C_{i+1} = max(A, min(80, 18 + ⌊p_{i+1}/5⌋))` (certificate §3). -/
def pressureCeiling (A : ℤ) (b : ℕ → ℤ) : ℕ → ℤ
  | 0 => 0
  | i + 1 => max A (min 80 (18 + pressure b (i + 1) / 5))

/-- **`hCrise` holds for the pressure ceiling** whenever `A ≥ 0` and the incumbent excess is nonnegative. -/
theorem pressureCeiling_rise (A : ℤ) (hA : 0 ≤ A) (b : ℕ → ℤ) (hb : ∀ i, 0 ≤ b i) (i : ℕ) :
    pressureCeiling A b i ≤ pressureCeiling A b (i + 1) + 1 := by
  cases i with
  | zero => simp only [pressureCeiling]; omega
  | succ j =>
    simp only [pressureCeiling]
    have hp : pressure b (j + 1) ≤ pressure b (j + 1 + 1) + 1 := by
      show pressure b (j + 1) ≤ max 0 (pressure b (j + 1) + 4 * b (j + 1) - 1) + 1
      have := hb (j + 1); omega
    have hd : pressure b (j + 1) / 5 ≤ pressure b (j + 1 + 1) / 5 + 1 := by omega
    omega

end Santa
