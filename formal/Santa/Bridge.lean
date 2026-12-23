/-
Stage A2 (A1g) · From concrete scan paths and concrete table semantics to the abstract obligations.

* `Vol n a r s`   : volume data (slack recursion, `0 ≤ s < 100`).
* `CPath n a r`   : a concrete reservation path (states linked by legal `Step`s from the empty start).
* `CPath.toReal`  : the derived `LastReturn.RealPath` (all its axioms proved).
* `Follows i σ := Dom σ (π.st i)`.
* `step_obligation`, `seed_obligation`, `start_obligation`: `H_step`, `H_seed`, `H_start` of `LastReturn.last_return`,
  proved from explicit *table semantics* (what the generated sets contain), which is what the C++ must implement.
-/
import Santa.Rooms
import Santa.LastReturn

open Multiset

namespace Santa
open LastReturn

/-- Volume data along the scan: `s_n = 0`, `s_i = s_{i+1} + 100 r_i − a_i`, `0 ≤ s_i < 100`. -/
structure Vol (n : ℕ) (a : ℕ → ℕ) (r s : ℕ → ℤ) : Prop where
  s_n : s n = 0
  s_step : ∀ i < n, s i = s (i + 1) + 100 * r i - a i
  s_range : ∀ i ≤ n, 0 ≤ s i ∧ s i < 100

/-- A concrete reservation path: legal scan steps from the empty start at cut `n`. -/
structure CPath (n : ℕ) (a : ℕ → ℕ) (r : ℕ → ℤ) where
  st : ℕ → SState
  start : st n = ⟨0, 0, 0, 0⟩
  step : ∀ i < n, Step (r i) (a i) (st (i + 1)) (st i)

/-- A legal step is a slack-preserving `Move`. -/
lemma Step.toMove {r : ℤ} {a : ℕ} {σ σ' : SState} (h : Step r a σ σ') : Move r a σ σ' := by
  cases h with
  | place x c' w' y hch hy hxy =>
    exact Move.place σ x c' w' y hy hxy (by unfold Choice at hch; omega)
  | openG x c' w' hch => exact Move.openGroup σ x c' w' hch.x_le (by unfold Choice at hch; omega)
  | covered ha hc =>
    exact Move.none σ (σ.c - 1) σ.w (by subst ha; push_cast [Nat.cast_sub hc]; ring)

lemma Step.w_le {r : ℤ} {a : ℕ} {σ σ' : SState} (h : Step r a σ σ') : σ.w ≤ σ'.w := by
  cases h with
  | place x c' w' y hch => exact (hch.transfer 0).2.1
  | openG x c' w' hch => exact (hch.transfer 0).2.1
  | covered => exact le_rfl

lemma Step.c_le4 {r : ℤ} {a : ℕ} {σ σ' : SState} (h : Step r a σ σ') (hc : σ.c ≤ 4) : σ'.c ≤ 4 := by
  cases h with
  | place x c' w' y hch => dsimp only; unfold Choice at hch; omega
  | openG x c' w' hch => dsimp only; unfold Choice at hch; omega
  | covered => dsimp only; omega

lemma Step.e_ge {r : ℤ} {a : ℕ} {σ σ' : SState} (h : Step r a σ σ') : σ.e - r ≤ σ'.e := by
  cases h <;> dsimp only <;> omega

section Path
variable {n : ℕ} {a : ℕ → ℕ} {r s : ℕ → ℤ}

/-- Downward induction on cuts. -/
lemma down_ind {P : ℕ → Prop} (h0 : P n) (hs : ∀ i < n, P (i + 1) → P i) : ∀ i ≤ n, P i := by
  intro i hi
  obtain ⟨k, rfl⟩ : ∃ k, i = n - k := ⟨n - i, by omega⟩
  induction k with
  | zero => simpa using h0
  | succ k ih =>
    rcases Nat.lt_or_ge k n with hk | hk
    · have := hs (n - (k + 1)) (by omega)
      rw [show n - (k + 1) + 1 = n - k by omega] at this
      exact this (ih (by omega))
    · rw [show n - (k + 1) = n - k by omega]; exact ih (by omega)

theorem CPath.slack (V : Vol n a r s) (π : CPath n a r) : ∀ i ≤ n, SlackEq (π.st i) (s i) := by
  apply down_ind
  · rw [π.start, V.s_n]; simp [SlackEq]
  · intro i hi h
    have := slack_step (π.step i hi).toMove h
    rwa [← V.s_step i hi] at this

theorem CPath.c_le4 (π : CPath n a r) : ∀ i ≤ n, (π.st i).c ≤ 4 := by
  apply down_ind
  · rw [π.start]; simp
  · intro i hi h; exact (π.step i hi).c_le4 h

theorem CPath.e_nonneg (V : Vol n a r s) (π : CPath n a r) (i : ℕ) (hi : i ≤ n) : 0 ≤ (π.st i).e :=
  e_nonneg_of_slack (π.slack V i hi) (V.s_range i hi).2

/-- The `RealPath` of a concrete path for data `D` built on the same `n`, rises and zero-slack flags. -/
def CPath.toReal (D : Data) (hn : D.n = n) (hr : ∀ j, D.r j = r j) (hz : ∀ j, D.zs j = decide (s j = 0))
    (V : Vol n a r s) (π : CPath n a r) : RealPath D where
  e i := (π.st i).e
  paid i := decide ((π.st i).w ≠ 0)
  d i := ∑ t ∈ Finset.Ico i D.n, D.u t * ((π.st t).e - D.b t)
  d_start := by simp
  d_step := by
    intro i hi
    rw [Finset.sum_eq_sum_Ico_succ_bot hi]; ring
  e_nonneg := fun i hi => π.e_nonneg V i (hn ▸ hi)
  e_lb := by
    intro j hj
    rw [hn] at hj
    have h1 := (π.step j hj).e_ge
    have h2 := π.e_nonneg V j (by omega)
    unfold tp; rw [hr]; omega
  e_lb_paid := by
    intro j hj hp
    rw [hn] at hj
    have h1 := (π.step j hj).e_ge
    have h2 := π.e_nonneg V j (by omega)
    unfold tq tp; rw [hr, hz]
    by_cases h0 : s j = 0
    · have hw : 0 < (π.st j).w := by simp at hp; omega
      have := paid_zero_slack (h0 ▸ π.slack V j (by omega)) hw
      simp [h0]; omega
    · simp [h0]; omega
  paid_mono := by
    intro i hi hp
    rw [hn] at hi
    have := (π.step i hi).w_le
    simp only [decide_eq_true_eq] at hp ⊢; omega

end Path

/-! ## Table semantics and the three obligations -/

/-- Key class flag: paid iff positive waste. -/
def clsOf (σ : SState) : Bool := decide (σ.w ≠ 0)

/-- The relaxed computation over keys `SState`. -/
def relaxedOf (D : Data) (Gen T : ℕ → Set (SState × ℤ)) : Relaxed D :=
  ⟨SState, SState.e, clsOf, Gen, T⟩

lemma dom_cls {A B : SState} (h : Dom A B) : clsOf A = decide (B.w ≠ 0) := by
  obtain ⟨-, hcl, -⟩ := h
  unfold clsOf; simp only [decide_eq_decide]; exact not_congr hcl

/-- **Expansion semantics (what the search must implement).** Every retained key at cut `i+1` either has all its
generated successors (`codeSucc`) in `Gen i` at price `p + u_i (e' − b_i)`, or is skipped because a retained key of no
higher price with the same excess, credit and waste replaces two of its rooms by their sum. -/
def ExpandSem (D : Data) (mergeOpen : Multiset ℕ → Multiset ℕ) (a : ℕ → ℕ)
    (Gen T : ℕ → Set (SState × ℤ)) : Prop :=
  ∀ i < D.n, ∀ σ p, (σ, p) ∈ T (i + 1) →
    (∀ σ', codeSucc mergeOpen (D.r i) (a i) σ σ' → (σ', p + D.u i * (σ'.e - D.b i)) ∈ Gen i) ∨
    (∃ σs ps, (σs, ps) ∈ T (i + 1) ∧ ps ≤ p ∧ σs.e = σ.e ∧ σs.c = σ.c ∧ σs.w = σ.w ∧
      ∃ y1 y2 R0, σ.R = y1 ::ₘ y2 ::ₘ R0 ∧ σs.R = (y1 + y2) ::ₘ R0)

/-- **`H_step` holds** for a concrete path under the expansion semantics, with `Follows i σ := Dom σ (π.st i)`. -/
theorem step_obligation {n : ℕ} {a : ℕ → ℕ} {r s : ℕ → ℤ} (D : Data) (hn : D.n = n)
    (hr : ∀ j, D.r j = r j) (hz : ∀ j, D.zs j = decide (s j = 0)) (V : Vol n a r s) (π : CPath n a r)
    {mergeOpen : Multiset ℕ → Multiset ℕ} (hM : MergeOK mergeOpen) (Gen T : ℕ → Set (SState × ℤ))
    (hE : ExpandSem D mergeOpen a Gen T) :
    let R := relaxedOf D Gen T
    let ρ := π.toReal D hn hr hz V
    ∀ i < D.n, ∀ σ p, (σ, p) ∈ R.T (i + 1) → Dom σ (π.st (i + 1)) → R.exc σ ≤ ρ.e (i + 1) →
      R.cls σ = ρ.paid (i + 1) →
      ∃ σ' p', (σ', p') ∈ R.Gen i ∧ Dom σ' (π.st i) ∧ R.exc σ' ≤ ρ.e i ∧ R.cls σ' = ρ.paid i ∧
        p' ≤ p + D.u i * (R.exc σ' - D.b i) := by
  intro R ρ i hi
  -- strong induction on the number of rooms (dominance chains are finite)
  suffices H : ∀ k, ∀ σ p, σ.R.card ≤ k → (σ, p) ∈ T (i + 1) → Dom σ (π.st (i + 1)) →
      ∃ σ' p', (σ', p') ∈ Gen i ∧ Dom σ' (π.st i) ∧ σ'.e ≤ (π.st i).e ∧ clsOf σ' = decide ((π.st i).w ≠ 0) ∧
        p' ≤ p + D.u i * (σ'.e - D.b i) by
    intro σ p hT hD _ _
    exact H _ σ p le_rfl hT hD
  intro k
  induction k with
  | zero =>
    intro σ p hk hT hD
    rcases hE i hi σ p hT with hexp | ⟨σs, ps, -, -, -, -, -, y1, y2, R0, hR, -⟩
    · obtain ⟨σ', hsucc, hD'⟩ := code_sim hM hD (by rw [hr] at *; exact π.step i (hn ▸ hi))
      exact ⟨σ', _, hexp σ' (by rwa [hr]), hD', hD'.e_le, dom_cls hD', le_rfl⟩
    · rw [hR] at hk; simp at hk
  | succ k ih =>
    intro σ p hk hT hD
    rcases hE i hi σ p hT with hexp | ⟨σs, ps, hTs, hps, he, hc, hw, y1, y2, R0, hR, hRs⟩
    · obtain ⟨σ', hsucc, hD'⟩ := code_sim hM hD (by rw [hr] at *; exact π.step i (hn ▸ hi))
      exact ⟨σ', _, hexp σ' (by rwa [hr]), hD', hD'.e_le, dom_cls hD', le_rfl⟩
    · have hσs : σs = ⟨σ.e, σ.c, (y1 + y2) ::ₘ R0, σ.w⟩ := by
        cases σs; simp only at he hc hw hRs; subst he hc hw hRs; rfl
      have hDs : Dom σs (π.st (i + 1)) := by rw [hσs]; exact dom_merge hD hR
      have hks : σs.R.card ≤ k := by rw [hRs]; rw [hR] at hk; simp at hk ⊢; omega
      obtain ⟨σ', p', hG, hD', hle, hcl, hp'⟩ := ih σs ps hks hTs hDs
      exact ⟨σ', p', hG, hD', hle, hcl, by linarith⟩

/-- **Seed semantics (what the search must implement).** For every cut `i < n`, excess `e ≥ 0` in the return range,
credit `c ≤ 4`, with `T = 100e + s_i − 2c`: a clean single-room seed `T/5` at price `C_{i+1} + 1 + u_i(e − b_i)`
when `5 ∣ T`, `T ≥ 0`, and a paid single-room seed `⌊(T−1)/5⌋` at price `J_{i+1} + 1 + u_i(e − b_i)` when `T > 0`.
Seed waste is the value implied by the slack identity (`0` clean, `T − 5v ∈ [1,5]` paid), as in the C++ keys. -/
def SeedSem (D : Data) (s : ℕ → ℤ) (Gen : ℕ → Set (SState × ℤ)) : Prop :=
  ∀ i < D.n, ∀ (e : ℤ) (c : ℕ), 0 ≤ e → c ≤ 4 →
    (e < D.b i ∨ (e = D.b i ∧ (D.C (i + 1) < D.C i ∨ D.g i = 1))) →
    (∀ v : ℕ, (5 * v : ℤ) = 100 * e + s i - 2 * c →
      (⟨e, c, v ::ₘ 0, 0⟩, D.C (i + 1) + 1 + D.u i * (e - D.b i)) ∈ Gen i) ∧
    (∀ v : ℕ, 0 < 100 * e + s i - 2 * c → (5 * v : ℤ) ≤ 100 * e + s i - 2 * c - 1 →
      100 * e + s i - 2 * c - 1 < 5 * v + 5 →
      (⟨e, c, v ::ₘ 0, (100 * e + s i - 2 * c - 5 * v).toNat⟩, D.J (i + 1) + 1 + D.u i * (e - D.b i)) ∈ Gen i)

/-- **`H_seed` holds** for a concrete path under the seed semantics. -/
theorem seed_obligation {n : ℕ} {a : ℕ → ℕ} {r s : ℕ → ℤ} (D : Data) (hn : D.n = n)
    (hr : ∀ j, D.r j = r j) (hz : ∀ j, D.zs j = decide (s j = 0)) (V : Vol n a r s) (π : CPath n a r)
    (Gen T : ℕ → Set (SState × ℤ)) (hS : SeedSem D s Gen) :
    ∀ i < D.n, 0 ≤ (π.toReal D hn hr hz V).e i →
      ((π.toReal D hn hr hz V).e i < D.b i ∨ ((π.toReal D hn hr hz V).e i = D.b i ∧
        (D.C (i + 1) < D.C i ∨ D.g i = 1))) →
      ∃ σ, (σ, seedBase D ((π.toReal D hn hr hz V).paid i) i + 1 +
          D.u i * ((π.toReal D hn hr hz V).e i - D.b i)) ∈ (relaxedOf D Gen T).Gen i ∧
        Dom σ (π.st i) ∧ (relaxedOf D Gen T).exc σ ≤ (π.toReal D hn hr hz V).e i ∧
        (relaxedOf D Gen T).cls σ = (π.toReal D hn hr hz V).paid i := by
  intro i hi he hrange
  change 0 ≤ (π.st i).e at he
  change (π.st i).e < D.b i ∨ ((π.st i).e = D.b i ∧ (D.C (i + 1) < D.C i ∨ D.g i = 1)) at hrange
  have hin : i ≤ n := by omega
  have hsl := π.slack V i hin
  have hc4 := π.c_le4 i hin
  have hseeds := hS i hi (π.st i).e (π.st i).c he hc4 hrange
  change ∃ σ : SState, (σ, seedBase D (decide ((π.st i).w ≠ 0)) i + 1 + D.u i * ((π.st i).e - D.b i)) ∈ Gen i ∧
    Dom σ (π.st i) ∧ σ.e ≤ (π.st i).e ∧ clsOf σ = decide ((π.st i).w ≠ 0)
  by_cases hw : (π.st i).w = 0
  · obtain ⟨-, -⟩ := seed_clean hsl hw
    have hsl' := hsl
    unfold SlackEq at hsl'; rw [hw] at hsl'
    refine ⟨⟨(π.st i).e, (π.st i).c, (π.st i).R.sum ::ₘ 0, 0⟩, ?_, dom_seed le_rfl (by simp [hw]), le_rfl,
      by simp [clsOf, hw]⟩
    have hmem := hseeds.1 (π.st i).R.sum (by push_cast at hsl' ⊢; linarith)
    simpa [seedBase, hw] using hmem
  · have hw1 : 1 ≤ (π.st i).w := by omega
    obtain ⟨hTpos, hle⟩ := seed_paid hsl hw1
    set T := 100 * (π.st i).e + s i - 2 * (π.st i).c with hT
    have hv : (((T - 1) / 5).toNat : ℤ) = (T - 1) / 5 := Int.toNat_of_nonneg (by omega)
    have hvR : (π.st i).R.sum ≤ ((T - 1) / 5).toNat := by
      have : ((π.st i).R.sum : ℤ) ≤ (((T - 1) / 5).toNat : ℤ) := by rw [hv]; exact hle
      exact_mod_cast this
    have hwpos : (T - 5 * (((T - 1) / 5).toNat : ℤ)).toNat ≠ 0 := by
      rw [hv]; intro h0; rw [Int.toNat_eq_zero] at h0; omega
    refine ⟨⟨(π.st i).e, (π.st i).c, ((T - 1) / 5).toNat ::ₘ 0, (T - 5 * (((T - 1) / 5).toNat : ℤ)).toNat⟩, ?_,
      dom_seed hvR ⟨fun h => absurd h hwpos, fun h => absurd h hw⟩, le_rfl, ?_⟩
    swap
    · unfold clsOf; rw [decide_eq_decide]; exact ⟨fun _ => hw, fun _ => hwpos⟩
    have hmem := hseeds.2 ((T - 1) / 5).toNat hTpos (by rw [hv]; omega) (by rw [hv]; omega)
    simpa [seedBase, hw] using hmem

/-- **`H_start` holds** if the empty key with price 0 is retained at cut `n`. -/
theorem start_obligation {n : ℕ} {a : ℕ → ℕ} {r s : ℕ → ℤ} (D : Data) (hn : D.n = n)
    (hr : ∀ j, D.r j = r j) (hz : ∀ j, D.zs j = decide (s j = 0)) (V : Vol n a r s) (π : CPath n a r)
    (Gen T : ℕ → Set (SState × ℤ)) (h0 : ((⟨0, 0, 0, 0⟩ : SState), (0 : ℤ)) ∈ T n) :
    ∃ σ, (σ, (0 : ℤ)) ∈ (relaxedOf D Gen T).T D.n ∧ Dom σ (π.st D.n) ∧
      (relaxedOf D Gen T).exc σ ≤ (π.toReal D hn hr hz V).e D.n ∧
      (relaxedOf D Gen T).cls σ = (π.toReal D hn hr hz V).paid D.n := by
  change ∃ σ : SState, (σ, (0 : ℤ)) ∈ T D.n ∧ Dom σ (π.st D.n) ∧ σ.e ≤ (π.st D.n).e ∧
    clsOf σ = decide ((π.st D.n).w ≠ 0)
  refine ⟨⟨0, 0, 0, 0⟩, hn ▸ h0, ?_, ?_, ?_⟩
  · rw [hn, π.start]; exact ⟨rfl, Iff.rfl, 0, 0, by simp, by simp, by simp, by simp, by simp⟩
  · rw [hn, π.start]
  · rw [hn, π.start]; simp [clsOf]

end Santa

namespace Santa
open LastReturn

/-- **Certificate for concrete paths.** Under the table semantics (expansion, seeds, start, tests/minimisation) and
the data facts, every concrete reservation path has `d_0 ≥ 0` once the run's final prices are `≥ 0` and `J_0 ≥ −1`. -/
theorem certificate_concrete {n : ℕ} {a : ℕ → ℕ} {r s : ℕ → ℤ} (D : Data) (hn : D.n = n)
    (hr : ∀ j, D.r j = r j) (hz : ∀ j, D.zs j = decide (s j = 0)) (V : Vol n a r s) (π : CPath n a r)
    (hu1 : ∀ i, 1 ≤ D.u i) (hJC : ∀ i, D.J i ≤ D.C i)
    (hJg : ∀ j, D.J j ≤ D.J (j + 1) + D.g j) (hg1 : ∀ j, D.g j ≤ 1)
    (hCrise : ∀ j, D.C j ≤ D.C (j + 1) + 1)
    {mergeOpen : Multiset ℕ → Multiset ℕ} (hM : MergeOK mergeOpen) (Gen T : ℕ → Set (SState × ℤ))
    (hE : ExpandSem D mergeOpen a Gen T) (hS : SeedSem D s Gen)
    (h0 : ((⟨0, 0, 0, 0⟩ : SState), (0 : ℤ)) ∈ T n)
    (hK : ∀ i < D.n, ∀ σ p, (σ, p) ∈ Gen i → p + h D i σ.e ≤ D.A →
      (clsOf σ = true → p + f D i σ.e ≤ D.J i) → ∃ p' ≤ p, (σ, p') ∈ T i)
    (hfinal : ∀ σ p, (σ, p) ∈ T 0 → 0 ≤ p) (hJ0 : -1 ≤ D.J 0) :
    0 ≤ (π.toReal D hn hr hz V).d 0 :=
  certificate hu1 hJC hJg hg1 hCrise (relaxedOf D Gen T) (π.toReal D hn hr hz V)
    (fun i σ => Dom σ (π.st i))
    (start_obligation D hn hr hz V π Gen T h0)
    (seed_obligation D hn hr hz V π Gen T hS)
    (step_obligation D hn hr hz V π hM Gen T hE)
    hK hfinal hJ0

end Santa
