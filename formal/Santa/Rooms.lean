/-
Stage A (A1g) · Room multisets, the concrete scan step, and the simulation relation `Dom`.

* `Choice a c w x c' w'` : the item-kind table of the certificate (§2) for the canonical alphabet.
* `Step r a σ σ'`       : an unrestricted legal move (place into any room `y ≥ x`, open a group, covered two).
* `codeSucc r a σ σ'`   : the moves the search actually generates: exact fill is exclusive, placements otherwise go
                          into rooms `y ≥ x`, openings may first merge two rooms (full array).
* `Dom A B`             : A's rooms, plus `k` deferred openings (virtual bins of 20 units), can hold all of B's rooms;
                          same credit; same class (`w = 0`); `A.e + k = B.e`.
Main result `code_sim`: if `Dom A B` and `B` makes any legal move, some generated successor of `A` dominates the result.
Zero rooms are kept in this model (the C++ omits them; see README).
-/
import Santa.Instantiate

open Multiset

namespace Santa

/-! ## The item-kind table -/

/-- Units consumed `x` and new credit/waste `c', w'` for an item of size `a` (pounds) at credit `c`, waste `w`:
ordinary items (a positive multiple of 5, at most 100) consume `a/5`; an uncovered two buys a pair (`x = 1`, credit 1,
waste +1) or a packet of five (`x = 2`, credit 4). Covered twos are the separate `Step.covered`. -/
def Choice (a c w x c' w' : ℕ) : Prop :=
  (a ≠ 2 ∧ 0 < a ∧ a % 5 = 0 ∧ a ≤ 100 ∧ x = a / 5 ∧ c' = c ∧ w' = w) ∨
  (a = 2 ∧ c = 0 ∧ ((x = 1 ∧ c' = 1 ∧ w' = w + 1) ∨ (x = 2 ∧ c' = 4 ∧ w' = w)))

lemma Choice.x_pos {a c w x c' w' : ℕ} (h : Choice a c w x c' w') : 1 ≤ x := by
  unfold Choice at h; omega

lemma Choice.x_le {a c w x c' w' : ℕ} (h : Choice a c w x c' w') : x ≤ 20 := by
  unfold Choice at h; omega

/-- The same choice made from a state with equal credit (waste shifted by the same increment). -/
lemma Choice.transfer {a c w x c' w' : ℕ} (h : Choice a c w x c' w') (wA : ℕ) :
    Choice a c wA x c' (wA + (w' - w)) ∧ w ≤ w' ∧ w' ≤ w + 1 := by
  unfold Choice at h ⊢; omega

/-- Unrestricted legal scan move for an item of size `a` with volume rise `r`. -/
inductive Step (r : ℤ) (a : ℕ) : SState → SState → Prop
  | place (σ : SState) (x c' w' y : ℕ) (hch : Choice a σ.c σ.w x c' w') (hy : y ∈ σ.R) (hxy : x ≤ y) :
      Step r a σ ⟨σ.e - r, c', (y - x) ::ₘ σ.R.erase y, w'⟩
  | openG (σ : SState) (x c' w' : ℕ) (hch : Choice a σ.c σ.w x c' w') :
      Step r a σ ⟨σ.e - r + 1, c', (20 - x) ::ₘ σ.R, w'⟩
  | covered (σ : SState) (ha : a = 2) (hc : 0 < σ.c) :
      Step r a σ ⟨σ.e - r, σ.c - 1, σ.R, σ.w⟩


/-! ## Packings and the simulation relation -/

/-- `Dom A B`: A's rooms (real bins) and `Pv.card` deferred openings (virtual bins of 20) hold all of B's rooms. -/
def Dom (A B : SState) : Prop :=
  A.c = B.c ∧ (A.w = 0 ↔ B.w = 0) ∧
  ∃ (Pr : Multiset (ℕ × Multiset ℕ)) (Pv : Multiset (Multiset ℕ)),
    Pr.map Prod.fst = A.R ∧ (∀ p ∈ Pr, p.2.sum ≤ p.1) ∧ (∀ m ∈ Pv, m.sum ≤ 20) ∧
    (Pr.map Prod.snd).join + Pv.join = B.R ∧ A.e + (Pv.card : ℤ) = B.e

lemma Dom.e_le {A B : SState} (h : Dom A B) : A.e ≤ B.e := by
  obtain ⟨-, -, Pr, Pv, -, -, -, -, he⟩ := h; omega

lemma join_erase {Pr : Multiset (ℕ × Multiset ℕ)} {p : ℕ × Multiset ℕ} (hp : p ∈ Pr) :
    (Pr.map Prod.snd).join = p.2 + ((Pr.erase p).map Prod.snd).join := by
  conv_lhs => rw [← cons_erase hp]
  rw [map_cons, join_cons]

lemma join_erase' {Pv : Multiset (Multiset ℕ)} {m : Multiset ℕ} (hm : m ∈ Pv) :
    Pv.join = m + (Pv.erase m).join := by
  conv_lhs => rw [← cons_erase hm]
  rw [join_cons]

lemma map_fst_split {Pr : Multiset (ℕ × Multiset ℕ)} {y : ℕ} {T : Multiset ℕ}
    (h : Pr.map Prod.fst = y ::ₘ T) : ∃ p ∈ Pr, p.1 = y ∧ (Pr.erase p).map Prod.fst = T := by
  have hy : y ∈ Pr.map Prod.fst := by rw [h]; exact mem_cons_self _ _
  obtain ⟨p, hp, rfl⟩ := mem_map.mp hy
  refine ⟨p, hp, rfl, ?_⟩
  rw [map_erase_of_mem _ _ hp, h, erase_cons_head]

lemma sum_place {m : Multiset ℕ} {b x : ℕ} (hb : b ∈ m) (hx : x ≤ b) :
    ((b - x) ::ₘ m.erase b).sum + x = m.sum := by
  rw [sum_cons, ← sum_erase hb]; omega

lemma class_step {wA wB wB' : ℕ} (hcl : wA = 0 ↔ wB = 0) (h1 : wB ≤ wB') (h2 : wB' ≤ wB + 1) :
    (wA + (wB' - wB) = 0 ↔ wB' = 0) := by
  constructor <;> intro h <;> omega

/-- **Mimic, real bin.** `B` places `x` into a room `b` held by a real bin `p`: `A` places `x` into that bin. -/
lemma dom_place_real {A B : SState} {r : ℤ} {a x c' w' b : ℕ} (hD : Dom A B)
    (hch : Choice a B.c B.w x c' w') (hxb : x ≤ b)
    (Pr : Multiset (ℕ × Multiset ℕ)) (Pv : Multiset (Multiset ℕ))
    (h1 : Pr.map Prod.fst = A.R) (h2 : ∀ p ∈ Pr, p.2.sum ≤ p.1) (h3 : ∀ m ∈ Pv, m.sum ≤ 20)
    (h4 : (Pr.map Prod.snd).join + Pv.join = B.R) (h5 : A.e + (Pv.card : ℤ) = B.e)
    (p : ℕ × Multiset ℕ) (hp : p ∈ Pr) (hbp : b ∈ p.2) :
    Step r a A ⟨A.e - r, c', (p.1 - x) ::ₘ A.R.erase p.1, A.w + (w' - B.w)⟩ ∧
    Dom ⟨A.e - r, c', (p.1 - x) ::ₘ A.R.erase p.1, A.w + (w' - B.w)⟩
        ⟨B.e - r, c', (b - x) ::ₘ B.R.erase b, w'⟩ := by
  obtain ⟨hc, hcl, -⟩ := hD
  obtain ⟨hchA, hw1, hw2⟩ := hch.transfer A.w
  have hbsum : b ≤ p.2.sum := le_sum_of_mem hbp
  have hpfit := h2 p hp
  have hpA : p.1 ∈ A.R := by rw [← h1]; exact mem_map_of_mem _ hp
  rw [← hc] at hchA
  refine ⟨Step.place A x c' _ p.1 hchA hpA (by omega), rfl, class_step hcl hw1 hw2, ?_⟩
  refine ⟨(p.1 - x, (b - x) ::ₘ p.2.erase b) ::ₘ Pr.erase p, Pv, ?_, ?_, h3, ?_, ?_⟩
  · rw [map_cons, map_erase_of_mem _ _ hp, h1]
  · intro q hq
    rcases mem_cons.mp hq with rfl | hq
    · have := sum_place hbp hxb; dsimp only; omega
    · exact h2 q (mem_of_mem_erase hq)
  · dsimp only
    rw [map_cons, join_cons, ← h4, join_erase hp]
    have hb2 : b ∈ p.2 + ((Pr.erase p).map Prod.snd).join := mem_add.mpr (Or.inl hbp)
    rw [erase_add_left_pos _ hb2, erase_add_left_pos _ hbp]
    simp only [cons_add, add_assoc]
  · dsimp only; omega

/-- **Mimic, virtual bin.** `B` places into a room held by a deferred opening: `A` opens now. -/
lemma dom_place_virtual {A B : SState} {r : ℤ} {a x c' w' b : ℕ} (hD : Dom A B)
    (hch : Choice a B.c B.w x c' w') (hxb : x ≤ b)
    (Pr : Multiset (ℕ × Multiset ℕ)) (Pv : Multiset (Multiset ℕ))
    (h1 : Pr.map Prod.fst = A.R) (h2 : ∀ p ∈ Pr, p.2.sum ≤ p.1) (h3 : ∀ m ∈ Pv, m.sum ≤ 20)
    (h4 : (Pr.map Prod.snd).join + Pv.join = B.R) (h5 : A.e + (Pv.card : ℤ) = B.e)
    (m : Multiset ℕ) (hm : m ∈ Pv) (hbm : b ∈ m) :
    Dom ⟨A.e - r + 1, c', (20 - x) ::ₘ A.R, A.w + (w' - B.w)⟩
        ⟨B.e - r, c', (b - x) ::ₘ B.R.erase b, w'⟩ := by
  obtain ⟨hc, hcl, -⟩ := hD
  obtain ⟨-, hw1, hw2⟩ := hch.transfer A.w
  have hbsum : b ≤ m.sum := le_sum_of_mem hbm
  have hmfit := h3 m hm
  refine ⟨rfl, class_step hcl hw1 hw2, (20 - x, (b - x) ::ₘ m.erase b) ::ₘ Pr, Pv.erase m, ?_, ?_, ?_, ?_, ?_⟩
  · rw [map_cons, h1]
  · intro q hq
    rcases mem_cons.mp hq with rfl | hq
    · have := sum_place hbm hxb; dsimp only; omega
    · exact h2 q hq
  · intro q hq; exact h3 q (mem_of_mem_erase hq)
  · rw [map_cons, join_cons, ← h4, join_erase' hm, erase_add_right_pos _ (by
        rw [mem_add]; exact Or.inl hbm), erase_add_left_pos _ hbm]
    simp only [cons_add, add_cons, add_comm, add_left_comm, add_assoc]
  · have hcard := card_erase_of_mem hm
    have hpos : 0 < Pv.card := card_pos_iff_exists_mem.mpr ⟨m, hm⟩
    dsimp only; rw [hcard]; push_cast [Nat.pred_eq_sub_one, Nat.cast_sub hpos]; omega

/-- **Mimic, opening.** -/
lemma dom_open {A B : SState} {r : ℤ} {a x c' w' : ℕ} (hD : Dom A B) (hch : Choice a B.c B.w x c' w') :
    Dom ⟨A.e - r + 1, c', (20 - x) ::ₘ A.R, A.w + (w' - B.w)⟩ ⟨B.e - r + 1, c', (20 - x) ::ₘ B.R, w'⟩ := by
  obtain ⟨-, hcl, Pr, Pv, h1, h2, h3, h4, h5⟩ := hD
  obtain ⟨-, hw1, hw2⟩ := hch.transfer A.w
  refine ⟨rfl, class_step hcl hw1 hw2, (20 - x, (20 - x) ::ₘ 0) ::ₘ Pr, Pv, ?_, ?_, h3, ?_, ?_⟩
  · rw [map_cons, h1]
  · intro q hq; rcases mem_cons.mp hq with rfl | hq
    · simp
    · exact h2 q hq
  · dsimp only; rw [map_cons, join_cons, ← h4]; simp only [cons_add, zero_add]
  · dsimp only; omega

/-- **Mimic, covered two.** -/
lemma dom_covered {A B : SState} {r : ℤ} (hD : Dom A B) :
    Dom ⟨A.e - r, A.c - 1, A.R, A.w⟩ ⟨B.e - r, B.c - 1, B.R, B.w⟩ := by
  obtain ⟨hc, hcl, Pr, Pv, h1, h2, h3, h4, h5⟩ := hD
  exact ⟨by dsimp only; rw [hc], hcl, Pr, Pv, h1, h2, h3, h4, by dsimp only; omega⟩

/-- **Exact fill against a placement into another real bin.** -/
lemma dom_exact_real {A B : SState} {r : ℤ} {a x c' w' b : ℕ} (hD : Dom A B)
    (hch : Choice a B.c B.w x c' w') (hxb : x ≤ b)
    (Pr : Multiset (ℕ × Multiset ℕ)) (Pv : Multiset (Multiset ℕ))
    (h1 : Pr.map Prod.fst = A.R) (h2 : ∀ p ∈ Pr, p.2.sum ≤ p.1) (h3 : ∀ m ∈ Pv, m.sum ≤ 20)
    (h4 : (Pr.map Prod.snd).join + Pv.join = B.R) (h5 : A.e + (Pv.card : ℤ) = B.e)
    (q : ℕ × Multiset ℕ) (hq : q ∈ Pr) (hqx : q.1 = x)
    (p : ℕ × Multiset ℕ) (hp : p ∈ Pr.erase q) (hbp : b ∈ p.2) :
    Dom ⟨A.e - r, c', (x - x) ::ₘ A.R.erase x, A.w + (w' - B.w)⟩
        ⟨B.e - r, c', (b - x) ::ₘ B.R.erase b, w'⟩ := by
  obtain ⟨hc, hcl, -⟩ := hD
  obtain ⟨-, hw1, hw2⟩ := hch.transfer A.w
  have hbsum : b ≤ p.2.sum := le_sum_of_mem hbp
  have hpfit := h2 p (mem_of_mem_erase hp)
  have hqfit := h2 q hq
  refine ⟨rfl, class_step hcl hw1 hw2,
    (x - x, 0) ::ₘ (p.1, ((b - x) ::ₘ p.2.erase b) + q.2) ::ₘ (Pr.erase q).erase p, Pv, ?_, ?_, h3, ?_, ?_⟩
  · dsimp only
    rw [← hqx, ← h1, ← map_erase_of_mem _ _ hq, map_cons, map_cons]
    dsimp only
    rw [← map_cons, cons_erase hp]
  · intro t ht
    rcases mem_cons.mp ht with rfl | ht
    · simp
    rcases mem_cons.mp ht with rfl | ht
    · have := sum_place hbp hxb; dsimp only; rw [sum_add]; omega
    · exact h2 t (mem_of_mem_erase (mem_of_mem_erase ht))
  · dsimp only
    rw [← h4, join_erase hq, join_erase hp]
    have hb1 : b ∈ p.2 + (((Pr.erase q).erase p).map Prod.snd).join := mem_add.mpr (Or.inl hbp)
    have hb2 : b ∈ q.2 + (p.2 + (((Pr.erase q).erase p).map Prod.snd).join) :=
      mem_add.mpr (Or.inr hb1)
    have hb3 : b ∈ q.2 + (p.2 + (((Pr.erase q).erase p).map Prod.snd).join) + Pv.join :=
      mem_add.mpr (Or.inl hb2)
    rw [erase_add_left_pos _ hb2, erase_add_right_pos _ hb1, erase_add_left_pos _ hbp]
    simp only [map_cons, join_cons]
    simp only [← singleton_add]
    abel
  · dsimp only; omega

/-- **Exact fill against a placement into a deferred opening.** -/
lemma dom_exact_virtual {A B : SState} {r : ℤ} {a x c' w' b : ℕ} (hD : Dom A B)
    (hch : Choice a B.c B.w x c' w') (hxb : x ≤ b)
    (Pr : Multiset (ℕ × Multiset ℕ)) (Pv : Multiset (Multiset ℕ))
    (h1 : Pr.map Prod.fst = A.R) (h2 : ∀ p ∈ Pr, p.2.sum ≤ p.1) (h3 : ∀ m ∈ Pv, m.sum ≤ 20)
    (h4 : (Pr.map Prod.snd).join + Pv.join = B.R) (h5 : A.e + (Pv.card : ℤ) = B.e)
    (q : ℕ × Multiset ℕ) (hq : q ∈ Pr) (hqx : q.1 = x)
    (m : Multiset ℕ) (hm : m ∈ Pv) (hbm : b ∈ m) :
    Dom ⟨A.e - r, c', (x - x) ::ₘ A.R.erase x, A.w + (w' - B.w)⟩
        ⟨B.e - r, c', (b - x) ::ₘ B.R.erase b, w'⟩ := by
  obtain ⟨hc, hcl, -⟩ := hD
  obtain ⟨-, hw1, hw2⟩ := hch.transfer A.w
  have hbsum : b ≤ m.sum := le_sum_of_mem hbm
  have hmfit := h3 m hm
  have hqfit := h2 q hq
  refine ⟨rfl, class_step hcl hw1 hw2, (x - x, 0) ::ₘ Pr.erase q,
    (((b - x) ::ₘ m.erase b) + q.2) ::ₘ Pv.erase m, ?_, ?_, ?_, ?_, ?_⟩
  · rw [map_cons, ← hqx, ← h1, ← map_erase_of_mem _ _ hq]
  · intro t ht
    rcases mem_cons.mp ht with rfl | ht
    · simp
    · exact h2 t (mem_of_mem_erase ht)
  · intro t ht
    rcases mem_cons.mp ht with rfl | ht
    · have := sum_place hbm hxb; rw [sum_add]; omega
    · exact h3 t (mem_of_mem_erase ht)
  · dsimp only
    rw [← h4, join_erase hq, join_erase' hm]
    have hb1 : b ∈ m + (Pv.erase m).join := mem_add.mpr (Or.inl hbm)
    rw [erase_add_right_pos _ hb1, erase_add_left_pos _ hbm]
    simp only [map_cons, join_cons]
    simp only [← singleton_add]
    abel
  · have hcard := card_erase_of_mem hm
    have hpos : 0 < Pv.card := card_pos_iff_exists_mem.mpr ⟨m, hm⟩
    dsimp only; rw [card_cons, hcard]; push_cast [Nat.pred_eq_sub_one, Nat.cast_sub hpos]; omega

/-- **Exact fill against an opening**: the opening is deferred (a new virtual bin holds the new room and the exact
room's planned contents). -/
lemma dom_exact_open {A B : SState} {r : ℤ} {a x c' w' : ℕ} (hD : Dom A B)
    (hch : Choice a B.c B.w x c' w')
    (Pr : Multiset (ℕ × Multiset ℕ)) (Pv : Multiset (Multiset ℕ))
    (h1 : Pr.map Prod.fst = A.R) (h2 : ∀ p ∈ Pr, p.2.sum ≤ p.1) (h3 : ∀ m ∈ Pv, m.sum ≤ 20)
    (h4 : (Pr.map Prod.snd).join + Pv.join = B.R) (h5 : A.e + (Pv.card : ℤ) = B.e)
    (q : ℕ × Multiset ℕ) (hq : q ∈ Pr) (hqx : q.1 = x) :
    Dom ⟨A.e - r, c', (x - x) ::ₘ A.R.erase x, A.w + (w' - B.w)⟩
        ⟨B.e - r + 1, c', (20 - x) ::ₘ B.R, w'⟩ := by
  obtain ⟨hc, hcl, -⟩ := hD
  obtain ⟨-, hw1, hw2⟩ := hch.transfer A.w
  have hqfit := h2 q hq
  have hx20 := hch.x_le
  refine ⟨rfl, class_step hcl hw1 hw2, (x - x, 0) ::ₘ Pr.erase q,
    ((20 - x) ::ₘ q.2) ::ₘ Pv, ?_, ?_, ?_, ?_, ?_⟩
  · rw [map_cons, ← hqx, ← h1, ← map_erase_of_mem _ _ hq]
  · intro t ht
    rcases mem_cons.mp ht with rfl | ht
    · simp
    · exact h2 t (mem_of_mem_erase ht)
  · intro t ht
    rcases mem_cons.mp ht with rfl | ht
    · rw [sum_cons]; omega
    · exact h3 t ht
  · dsimp only
    rw [← h4, join_erase hq]
    simp only [map_cons, join_cons]
    simp only [← singleton_add]
    abel
  · dsimp only; rw [card_cons]; push_cast; omega

/-- **Merging two rooms** (dominance skip; full-array merge) preserves domination. -/
lemma dom_merge {A B : SState} {y1 y2 : ℕ} {T : Multiset ℕ} (hD : Dom A B) (hR : A.R = y1 ::ₘ y2 ::ₘ T) :
    Dom ⟨A.e, A.c, (y1 + y2) ::ₘ T, A.w⟩ B := by
  obtain ⟨hc, hcl, Pr, Pv, h1, h2, h3, h4, h5⟩ := hD
  rw [hR] at h1
  obtain ⟨p1, hp1, hp1y, h1'⟩ := map_fst_split h1
  obtain ⟨p2, hp2, hp2y, h1''⟩ := map_fst_split h1'
  refine ⟨hc, hcl, (y1 + y2, p1.2 + p2.2) ::ₘ (Pr.erase p1).erase p2, Pv, ?_, ?_, h3, ?_, h5⟩
  · rw [map_cons, h1'']
  · intro t ht
    rcases mem_cons.mp ht with rfl | ht
    · have := h2 p1 hp1; have := h2 p2 (mem_of_mem_erase hp2); dsimp only; rw [sum_add]; omega
    · exact h2 t (mem_of_mem_erase (mem_of_mem_erase ht))
  · rw [← h4, join_erase hp1, join_erase hp2]
    simp only [map_cons, join_cons]
    abel

/-- **Return seed**: one room at least the real total room, same excess, credit and class, dominates. -/
lemma dom_seed {B : SState} {v ws : ℕ} (hv : B.R.sum ≤ v) (hcl : ws = 0 ↔ B.w = 0) :
    Dom ⟨B.e, B.c, v ::ₘ 0, ws⟩ B := by
  refine ⟨rfl, hcl, (v, B.R) ::ₘ 0, 0, by simp, ?_, by simp, by simp, by simp⟩
  intro t ht; rw [mem_cons] at ht; rcases ht with rfl | ht
  · exact hv
  · simp at ht

/-! ## The generated successors and the main simulation theorem -/

/-- The room transformation applied before an opening: identity, or the merge of two rooms (full array). -/
def MergeOK (mergeOpen : Multiset ℕ → Multiset ℕ) : Prop :=
  ∀ R, mergeOpen R = R ∨ ∃ y1 y2 T, R = y1 ::ₘ y2 ::ₘ T ∧ mergeOpen R = (y1 + y2) ::ₘ T

/-- Successors generated by the search from key `σ` for an item of size `a` with rise `r` (before the price tests):
a covered two consumes credit; otherwise, for each reservation/ordinary choice `x`, an exact room `x` is taken
**exclusively**; if none exists, any room `y ≥ x` may be used, or a group is opened (after `mergeOpen`). -/
def codeSucc (mergeOpen : Multiset ℕ → Multiset ℕ) (r : ℤ) (a : ℕ) (σ σ' : SState) : Prop :=
  (a = 2 ∧ 0 < σ.c ∧ σ' = ⟨σ.e - r, σ.c - 1, σ.R, σ.w⟩) ∨
  ∃ x c' w', Choice a σ.c σ.w x c' w' ∧
    ((x ∈ σ.R ∧ σ' = ⟨σ.e - r, c', (x - x) ::ₘ σ.R.erase x, w'⟩) ∨
     (x ∉ σ.R ∧ ((∃ y ∈ σ.R, x ≤ y ∧ σ' = ⟨σ.e - r, c', (y - x) ::ₘ σ.R.erase y, w'⟩) ∨
        σ' = ⟨σ.e - r + 1, c', (20 - x) ::ₘ mergeOpen σ.R, w'⟩)))

lemma dom_mergeOpen {mergeOpen : Multiset ℕ → Multiset ℕ} (hM : MergeOK mergeOpen) {A B : SState}
    (hD : Dom A B) : Dom ⟨A.e, A.c, mergeOpen A.R, A.w⟩ B := by
  rcases hM A.R with h | ⟨y1, y2, T, hR, hm⟩
  · rw [h]; exact hD
  · rw [hm]; exact dom_merge hD hR

/-- Merging before an opening only touches real bins: the same contents fit the merged rooms. -/
lemma merge_pack {mergeOpen : Multiset ℕ → Multiset ℕ} (hM : MergeOK mergeOpen) {R : Multiset ℕ}
    {Pr : Multiset (ℕ × Multiset ℕ)} (h1 : Pr.map Prod.fst = R) (h2 : ∀ p ∈ Pr, p.2.sum ≤ p.1) :
    ∃ Pr' : Multiset (ℕ × Multiset ℕ), Pr'.map Prod.fst = mergeOpen R ∧ (∀ p ∈ Pr', p.2.sum ≤ p.1) ∧
      (Pr'.map Prod.snd).join = (Pr.map Prod.snd).join := by
  rcases hM R with h | ⟨y1, y2, T, hR, hm⟩
  · exact ⟨Pr, by rw [h, h1], h2, rfl⟩
  · rw [hR] at h1
    obtain ⟨p1, hp1, hp1y, h1'⟩ := map_fst_split h1
    obtain ⟨p2, hp2, hp2y, h1''⟩ := map_fst_split h1'
    refine ⟨(y1 + y2, p1.2 + p2.2) ::ₘ (Pr.erase p1).erase p2, ?_, ?_, ?_⟩
    · rw [map_cons, h1'', hm]
    · intro t ht
      rcases mem_cons.mp ht with rfl | ht
      · have := h2 p1 hp1; have := h2 p2 (mem_of_mem_erase hp2); dsimp only; rw [sum_add]; omega
      · exact h2 t (mem_of_mem_erase (mem_of_mem_erase ht))
    · rw [join_erase hp1, join_erase hp2]
      simp only [map_cons, join_cons]
      abel

lemma mem_join_map {Pr : Multiset (ℕ × Multiset ℕ)} {y : ℕ} (h : y ∈ (Pr.map Prod.snd).join) :
    ∃ p ∈ Pr, y ∈ p.2 := by
  obtain ⟨s, hs, hy⟩ := mem_join.mp h
  obtain ⟨p, hp, rfl⟩ := mem_map.mp hs
  exact ⟨p, hp, hy⟩

/-- **Main simulation theorem (H_step core).** If `A` dominates `B` and `B` makes any legal move, then one of the
successors the search generates from `A` dominates the result. In particular its excess is at most `B`'s
(`Dom.e_le`), its credit is equal and its class is the same. -/
theorem code_sim {mergeOpen : Multiset ℕ → Multiset ℕ} (hM : MergeOK mergeOpen) {r : ℤ} {a : ℕ}
    {A B B' : SState} (hD : Dom A B) (hS : Step r a B B') :
    ∃ A', codeSucc mergeOpen r a A A' ∧ Dom A' B' := by
  have hD0 := hD
  obtain ⟨hc, hcl, Pr, Pv, h1, h2, h3, h4, h5⟩ := hD
  cases hS with
  | covered ha hcB =>
    exact ⟨_, Or.inl ⟨ha, by rw [hc]; exact hcB, rfl⟩, dom_covered hD0⟩
  | place x c' w' y hch hy hxy =>
    obtain ⟨hchA, -, -⟩ := hch.transfer A.w
    rw [← hc] at hchA
    have hy' : y ∈ (Pr.map Prod.snd).join + Pv.join := by rw [h4]; exact hy
    by_cases hx : x ∈ A.R
    · refine ⟨_, Or.inr ⟨x, c', _, hchA, Or.inl ⟨hx, rfl⟩⟩, ?_⟩
      obtain ⟨q, hq, hqx⟩ := mem_map.mp (h1 ▸ hx : x ∈ Pr.map Prod.fst)
      rcases mem_add.mp hy' with hyr | hyv
      · obtain ⟨p, hp, hyp⟩ := mem_join_map hyr
        by_cases hpq : p = q
        · subst hpq
          have := (dom_place_real (r := r) hD0 hch hxy Pr Pv h1 h2 h3 h4 h5 p hp hyp).2
          rwa [hqx] at this
        · exact dom_exact_real hD0 hch hxy Pr Pv h1 h2 h3 h4 h5 q hq hqx p
            ((mem_erase_of_ne hpq).mpr hp) hyp
      · obtain ⟨m, hm, hym⟩ := mem_join.mp hyv
        exact dom_exact_virtual hD0 hch hxy Pr Pv h1 h2 h3 h4 h5 q hq hqx m hm hym
    · rcases mem_add.mp hy' with hyr | hyv
      · obtain ⟨p, hp, hyp⟩ := mem_join_map hyr
        obtain ⟨hstep, hdom⟩ := dom_place_real (r := r) hD0 hch hxy Pr Pv h1 h2 h3 h4 h5 p hp hyp
        have hpA : p.1 ∈ A.R := by rw [← h1]; exact mem_map_of_mem _ hp
        have hxp : x ≤ p.1 := le_trans hxy (le_trans (le_sum_of_mem hyp) (h2 p hp))
        exact ⟨_, Or.inr ⟨x, c', _, hchA, Or.inr ⟨hx, Or.inl ⟨p.1, hpA, hxp, rfl⟩⟩⟩, hdom⟩
      · obtain ⟨m, hm, hym⟩ := mem_join.mp hyv
        obtain ⟨Pr', g1, g2, g4⟩ := merge_pack hM h1 h2
        have hDm : Dom ⟨A.e, A.c, mergeOpen A.R, A.w⟩ B :=
          ⟨hc, hcl, Pr', Pv, g1, g2, h3, by rw [g4]; exact h4, h5⟩
        exact ⟨_, Or.inr ⟨x, c', _, hchA, Or.inr ⟨hx, Or.inr rfl⟩⟩,
          dom_place_virtual (A := ⟨A.e, A.c, mergeOpen A.R, A.w⟩) hDm hch hxy Pr' Pv g1 g2 h3
            (by rw [g4]; exact h4) h5 m hm hym⟩
  | openG x c' w' hch =>
    obtain ⟨hchA, -, -⟩ := hch.transfer A.w
    rw [← hc] at hchA
    by_cases hx : x ∈ A.R
    · obtain ⟨q, hq, hqx⟩ := mem_map.mp (h1 ▸ hx : x ∈ Pr.map Prod.fst)
      exact ⟨_, Or.inr ⟨x, c', _, hchA, Or.inl ⟨hx, rfl⟩⟩,
        dom_exact_open hD0 hch Pr Pv h1 h2 h3 h4 h5 q hq hqx⟩
    · exact ⟨_, Or.inr ⟨x, c', _, hchA, Or.inr ⟨hx, Or.inr rfl⟩⟩,
        dom_open (A := ⟨A.e, A.c, mergeOpen A.R, A.w⟩) (dom_mergeOpen hM hD0) hch⟩

end Santa
