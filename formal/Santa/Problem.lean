/-
Stage 1 · The ordered capacitated partition problem, the suffix-count identity and the volume bound.

Representation of a partition (design choice). A plan is given by its *leader map* `lead`, sending every item
`i < n` to the largest index of its group. The groups are the fibres of `lead`; the leaders are the fixed points.
The axioms `i ≤ lead i`, `lead (lead i) = lead i` say exactly that the leader belongs to its own group and is its
maximum (`group_max` below), so every partition into nonempty groups has exactly one such map and vice versa.
This makes `max G` definitional and keeps all sums over `Finset.range n`.
-/
import Mathlib

open Finset

namespace Santa

/-- An ordered instance: `n` items with sizes `c i` (only `i < n` matters), capacity `W`, fixed cost `L`. -/
structure Inst where
  n : ℕ
  W : ℕ
  L : ℕ
  c : ℕ → ℕ

/-- A feasible plan, encoded by its leader map (see the module docstring). -/
structure Plan (I : Inst) where
  lead : ℕ → ℕ
  lead_lt : ∀ i < I.n, lead i < I.n
  le_lead : ∀ i < I.n, i ≤ lead i
  lead_idem : ∀ i < I.n, lead (lead i) = lead i
  /-- capacity: every group's total size is at most `W` -/
  cap : ∀ j < I.n, ∑ i ∈ (range I.n).filter (fun i => lead i = j), I.c i ≤ I.W

variable {I : Inst}

/-- The group led by `j`. -/
def group (P : Plan I) (j : ℕ) : Finset ℕ := (range I.n).filter (fun i => P.lead i = j)

/-- The leaders (= group maxima). -/
def leaders (P : Plan I) : Finset ℕ := (range I.n).filter (fun j => P.lead j = j)

/-- The leader is the maximum of its (nonempty) group. -/
theorem group_max (P : Plan I) {j : ℕ} (hj : j ∈ leaders P) :
    j ∈ group P j ∧ ∀ i ∈ group P j, i ≤ j := by
  simp only [leaders, group, mem_filter, mem_range] at *
  refine ⟨hj, fun i hi => ?_⟩
  rw [← hi.2]; exact P.le_lead i hi.1

/-- Every item lies in the group of a leader. -/
theorem lead_mem_leaders (P : Plan I) {i : ℕ} (hi : i < I.n) : P.lead i ∈ leaders P := by
  simp only [leaders, mem_filter, mem_range]
  exact ⟨P.lead_lt i hi, P.lead_idem i hi⟩

/-- The exact objective `F(P) = Σ_G (L + 1 + max G)`. -/
def cost (P : Plan I) : ℕ := ∑ j ∈ leaders P, (I.L + 1 + j)

/-- Suffix counts `B_t = #{G : max G ≥ t}`. -/
def B (P : Plan I) (t : ℕ) : ℕ := ((leaders P).filter (fun j => t ≤ j)).card

/-- Suffix volume `S_t = Σ_{i ≥ t} c_i`. -/
def S (I : Inst) (t : ℕ) : ℕ := ∑ i ∈ (range I.n).filter (fun i => t ≤ i), I.c i

lemma card_le_of_lt {n j : ℕ} (hj : j < n) : ((range n).filter (fun t => t ≤ j)).card = j + 1 := by
  have : (range n).filter (fun t => t ≤ j) = range (j + 1) := by
    ext t; simp only [mem_filter, mem_range]; omega
  rw [this, card_range]

/-- **Suffix-count identity** `F(P) = L·B_0 + Σ_{t<n} B_t`. -/
theorem cost_eq (P : Plan I) : cost P = I.L * B P 0 + ∑ t ∈ range I.n, B P t := by
  have hB0 : B P 0 = (leaders P).card := by
    simp [B]
  have hsum : ∑ t ∈ range I.n, B P t = ∑ j ∈ leaders P, (j + 1) := by
    simp only [B, card_eq_sum_ones, sum_filter]
    rw [sum_comm]
    refine sum_congr rfl (fun j hj => ?_)
    have hjn : j < I.n := by simp [leaders] at hj; exact hj.1
    rw [← sum_filter, ← card_eq_sum_ones, card_le_of_lt hjn]
  rw [hB0, hsum, cost, card_eq_sum_ones, mul_sum, ← sum_add_distrib]
  refine sum_congr rfl (fun j _ => ?_)
  ring

/-- **Volume bound**, multiplicative form: `S_t ≤ W·B_t`. -/
theorem volume (P : Plan I) (t : ℕ) : S I t ≤ I.W * B P t := by
  classical
  set T := (leaders P).filter (fun j => t ≤ j)
  set A := (range I.n).filter (fun i => t ≤ i)
  have hmap : ∀ i ∈ A, P.lead i ∈ T := by
    intro i hi
    simp only [A, mem_filter, mem_range] at hi
    simp only [T, mem_filter]
    exact ⟨lead_mem_leaders P hi.1, le_trans hi.2 (P.le_lead i hi.1)⟩
  have hfib := sum_fiberwise_of_maps_to hmap I.c
  unfold S
  rw [← hfib, B, mul_comm, card_eq_sum_ones, sum_mul, one_mul]
  refine sum_le_sum (fun j hj => ?_)
  have hjn : j < I.n := by
    simp only [T, leaders, mem_filter, mem_range] at hj; exact hj.1.1
  calc ∑ i ∈ A with P.lead i = j, I.c i
      ≤ ∑ i ∈ (range I.n).filter (fun i => P.lead i = j), I.c i := by
        apply sum_le_sum_of_subset
        intro i hi; simp only [A, mem_filter] at hi ⊢; exact ⟨hi.1.1, hi.2⟩
    _ ≤ I.W := P.cap j hjn

/-- **Volume bound** `B_t ≥ ⌈S_t / W⌉` (natural-number ceiling division). -/
theorem volume_ceil (P : Plan I) (hW : 0 < I.W) (t : ℕ) : (S I t + I.W - 1) / I.W ≤ B P t := by
  have h := volume P t
  have : (S I t + I.W - 1) / I.W < B P t + 1 := by
    rw [Nat.div_lt_iff_lt_mul hW]
    rw [add_mul, one_mul, mul_comm]; omega
  omega

/-- Position weights: `u_0 = L + 1`, `u_t = 1` otherwise. -/
def u (I : Inst) (t : ℕ) : ℕ := if t = 0 then I.L + 1 else 1

/-- Weighted form `F(P) = Σ_{t<n} u_t B_t` (for `n > 0`). -/
theorem cost_eq_weighted (P : Plan I) (hn : 0 < I.n) :
    cost P = ∑ t ∈ range I.n, u I t * B P t := by
  rw [cost_eq]
  obtain ⟨m, hm⟩ : ∃ m, I.n = m + 1 := ⟨I.n - 1, by omega⟩
  rw [hm, sum_range_succ', sum_range_succ']
  simp only [u, add_eq_zero, one_ne_zero, and_false, ite_false, ite_true, one_mul]
  ring

/-- Volume ceilings `V_t = ⌈S_t / W⌉`. -/
def V (I : Inst) (t : ℕ) : ℕ := (S I t + I.W - 1) / I.W

/-- **Relative price identity**: for any two plans, with excesses `e_t = B_t(P) − V_t` and `b_t = B_t(U) − V_t`,
`F(P) − F(U) = Σ_t u_t (e_t − b_t)`. This is the quantity `d_0` of the certificate. -/
theorem price_identity (P U : Plan I) (hn : 0 < I.n) :
    (cost P : ℤ) - cost U =
      ∑ t ∈ range I.n, (u I t : ℤ) * (((B P t : ℤ) - V I t) - ((B U t : ℤ) - V I t)) := by
  rw [cost_eq_weighted P hn, cost_eq_weighted U hn]
  push_cast
  rw [← sum_sub_distrib]
  refine sum_congr rfl (fun t _ => ?_)
  ring

/-- Excess is nonnegative: `B_t(P) ≥ V_t` (needs `W > 0`). -/
theorem excess_nonneg (P : Plan I) (hW : 0 < I.W) (t : ℕ) : V I t ≤ B P t := volume_ceil P hW t

end Santa
