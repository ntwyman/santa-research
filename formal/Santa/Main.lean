/-
End-to-end assembly: from the abstract certificate (Stage 2) to `cost U ≤ cost P` for plans (Stage 1),
with the reservation conversion stated as an explicit hypothesis `hconv`.
-/
import Santa.Problem
import Santa.LastReturn
import Santa.Instantiate

open Finset

namespace Santa
open LastReturn

/-- Prices of a real path are suffix sums of charges: `d_i = Σ_{i ≤ t < n} u_t (e_t − b_t)`. -/
theorem RealPath.d_eq_sum {D : Data} (π : RealPath D) :
    ∀ m i, i + m = D.n → π.d i = ∑ t ∈ Ico i D.n, D.u t * (π.e t - D.b t)
  | 0, i, hi => by
    have : i = D.n := by omega
    subst this; simp [π.d_start]
  | m + 1, i, hi => by
    have hlt : i < D.n := by omega
    rw [π.d_step i hlt, RealPath.d_eq_sum π m (i + 1) (by omega),
      Finset.sum_eq_sum_Ico_succ_bot hlt]
    ring

theorem RealPath.d_zero {D : Data} (π : RealPath D) :
    π.d 0 = ∑ t ∈ range D.n, D.u t * (π.e t - D.b t) := by
  rw [range_eq_Ico]; exact RealPath.d_eq_sum π D.n 0 (by simp)

variable {I : Inst}

/-- **Assembly.** Let `D` be the run's data built from the incumbent `U` (`u` = position weights, `b` = excess of
`U`). If a real path `π` has excesses bounded by those of a plan `P` (the reservation conversion's guarantee,
`B_t(π) ≤ B_t(P)`) and the certificate gives `0 ≤ d_0(π)`, then `cost U ≤ cost P`. -/
theorem optimality_of_path (U P : Plan I) (hn : 0 < I.n) (D : Data) (hDn : D.n = I.n)
    (hDu : ∀ t, D.u t = (u I t : ℤ)) (hDb : ∀ t, D.b t = exc U t)
    (π : RealPath D) (hconv : ∀ t < I.n, π.e t ≤ exc P t) (hπ : 0 ≤ π.d 0) :
    cost U ≤ cost P := by
  have hid := price_identity P U hn
  rw [RealPath.d_zero, hDn] at hπ
  have hle : ∑ t ∈ range I.n, D.u t * (π.e t - D.b t) ≤
      ∑ t ∈ range I.n, (u I t : ℤ) * (((B P t : ℤ) - V I t) - ((B U t : ℤ) - V I t)) := by
    refine sum_le_sum (fun t ht => ?_)
    rw [hDu, hDb]
    have h1 := hconv t (mem_range.mp ht)
    unfold exc at h1 ⊢
    exact mul_le_mul_of_nonneg_left (by linarith) (by positivity)
  have : (0 : ℤ) ≤ (cost P : ℤ) - cost U := by linarith
  omega

/-- **End-to-end optimality theorem (conditional on the implementation obligations).** If for every plan `P` there
is a real path `π` dominated by `P` (conversion) for which the run satisfies the obligations of
`LastReturn.certificate`, and the run ends with all final prices `≥ 0` and `J_0 ≥ −1`, then `U` is optimal. -/
theorem optimality (U : Plan I) (hn : 0 < I.n) (D : Data) (hDn : D.n = I.n)
    (hDu : ∀ t, D.u t = (u I t : ℤ)) (hDb : ∀ t, D.b t = exc U t)
    (hu1 : ∀ i, 1 ≤ D.u i) (hJC : ∀ i, D.J i ≤ D.C i)
    (hJg : ∀ j, D.J j ≤ D.J (j + 1) + D.g j) (hg1 : ∀ j, D.g j ≤ 1)
    (hCrise : ∀ j, D.C j ≤ D.C (j + 1) + 1)
    (R : Relaxed D) (hfinal : ∀ σ p, (σ, p) ∈ R.T 0 → 0 ≤ p) (hJ0 : -1 ≤ D.J 0)
    (cert : ∀ P : Plan I, ∃ (π : RealPath D) (Follows : ℕ → R.Key → Prop),
      (∀ t < I.n, π.e t ≤ exc P t) ∧
      (∃ σ, (σ, (0 : ℤ)) ∈ R.T D.n ∧ Follows D.n σ ∧ R.exc σ ≤ π.e D.n ∧ R.cls σ = π.paid D.n) ∧
      (∀ i < D.n, 0 ≤ π.e i →
        (π.e i < D.b i ∨ (π.e i = D.b i ∧ (D.C (i + 1) < D.C i ∨ D.g i = 1))) →
        ∃ σ, (σ, seedBase D (π.paid i) i + 1 + D.u i * (π.e i - D.b i)) ∈ R.Gen i ∧
          Follows i σ ∧ R.exc σ ≤ π.e i ∧ R.cls σ = π.paid i) ∧
      (∀ i < D.n, ∀ σ p, (σ, p) ∈ R.T (i + 1) → Follows (i + 1) σ → R.exc σ ≤ π.e (i + 1) →
        R.cls σ = π.paid (i + 1) →
        ∃ σ' p', (σ', p') ∈ R.Gen i ∧ Follows i σ' ∧ R.exc σ' ≤ π.e i ∧ R.cls σ' = π.paid i ∧
          p' ≤ p + D.u i * (R.exc σ' - D.b i)) ∧
      (∀ i < D.n, ∀ σ p, (σ, p) ∈ R.Gen i → p + h D i (R.exc σ) ≤ D.A →
        (R.cls σ = true → p + f D i (R.exc σ) ≤ D.J i) → ∃ p' ≤ p, (σ, p') ∈ R.T i)) :
    ∀ P : Plan I, cost U ≤ cost P := by
  intro P
  obtain ⟨π, Follows, hconv, hs, hseed, hstep, hkeep⟩ := cert P
  have := certificate hu1 hJC hJg hg1 hCrise R π Follows hs hseed hstep hkeep hfinal hJ0
  exact optimality_of_path U P hn D hDn hDu hDb π hconv this

end Santa
