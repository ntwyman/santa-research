/-
Stage B (A1g) · The reservation-path conversion: from any plan `P` of a canonical instance to a concrete scan path
`π` (legal `Step`s from the empty start) with `e_t(π) ≤ exc P t` at every cut.

Construction (FIFO by decreasing group maximum, in closed form at every cut):
* each leader `G` gets the packet list `types (tw G)` (`true` = packet of five, `false` = pair);
* `RL` lists all reservations, leaders in decreasing order (`dl 0 n` = `n−1, …, 0`);
* `Dp k` = deliveries of the first `k` reservations; `m i` = number of twos at indices `≥ i`;
* at cut `i` the first `kb i = min {k | m i ≤ Dp k}` reservations are bought; credit `Dp (kb i) − m i`;
* a group is open at cut `i` if it has an ordinary item `≥ i` or a bought reservation; its room is `20 − used`.
-/
import Santa.Bridge

open Finset

namespace Santa

/-! ## Packet lists -/

/-- Reservation types for a group with `t` twos: `⌊t/5⌋` packets, then a pair (remainder 1–2) or a packet (3–4). -/
def types (t : ℕ) : List Bool :=
  List.replicate (t / 5) true ++ (if t % 5 = 0 then [] else if t % 5 ≤ 2 then [false] else [true])

/-- Deliveries (twos covered) and size (units of five) of a reservation. -/
def dlv (b : Bool) : ℕ := if b then 5 else 2
def szu (b : Bool) : ℕ := if b then 2 else 1

lemma types_dlv (t : ℕ) : ((types t).map dlv).sum = resvDeliv t := by
  unfold types resvDeliv
  split_ifs <;> simp [dlv, List.sum_replicate] <;> ring

lemma types_szu (t : ℕ) : 5 * ((types t).map szu).sum = resvSize t := by
  unfold types resvSize
  split_ifs <;> simp [szu, List.sum_replicate] <;> ring

/-! ## Descending index lists and sums -/

/-- `dl i n = [n−1, n−2, …, i]`. -/
def dl (i n : ℕ) : List ℕ := (List.range' i (n - i)).reverse

lemma list_sum_range (φ : ℕ → ℕ) : ∀ m, ((List.range m).map φ).sum = ∑ k ∈ range m, φ k
  | 0 => by simp
  | m + 1 => by
    rw [List.range_succ, List.map_append, List.sum_append, list_sum_range φ m, sum_range_succ]; simp

lemma list_sum_dl (g : ℕ → ℕ) {i n : ℕ} (h : i ≤ n) : ((dl i n).map g).sum = ∑ G ∈ Ico i n, g G := by
  unfold dl
  rw [List.map_reverse, List.sum_reverse, List.range'_eq_map_range, List.map_map, Finset.sum_Ico_eq_sum_range]
  exact list_sum_range _ _

lemma dl_split {i n : ℕ} (h : i ≤ n) : dl 0 n = dl i n ++ dl 0 i := by
  unfold dl
  rw [← List.reverse_append]
  congr 1
  have := List.range'_append (s := 0) (m := i) (n := n - i) (step := 1)
  simp only [zero_add, one_mul, Nat.sub_zero] at this ⊢
  rw [this]; congr 1; omega

lemma mem_dl {i n G : ℕ} : G ∈ dl i n ↔ i ≤ G ∧ G < n := by
  unfold dl; rw [List.mem_reverse, List.mem_range']; constructor
  · rintro ⟨k, hk, rfl⟩; omega
  · rintro ⟨h1, h2⟩; exact ⟨G - i, by omega, by omega⟩

lemma sum_map_flatMap {α β : Type} (l : List α) (g : α → List β) (φ : β → ℕ) :
    ((l.flatMap g).map φ).sum = (l.map (fun x => ((g x).map φ).sum)).sum := by
  induction l with
  | nil => simp
  | cons x l ih => simp [List.flatMap_cons, List.sum_append, ih]

variable {I : Inst}

/-! ## The reservation list of a plan -/

/-- Number of twos in the group led by `G`. -/
def tw (P : Plan I) (G : ℕ) : ℕ := ((group P G).filter (fun j => I.c j = 2)).card

/-- Block of reservations of leader `G` (empty for non-leaders). -/
def blk (P : Plan I) (G : ℕ) : List (ℕ × Bool) :=
  if P.lead G = G then (types (tw P G)).map (fun b => (G, b)) else []

/-- All reservations, leaders in decreasing order. -/
def RL (P : Plan I) : List (ℕ × Bool) := (dl 0 I.n).flatMap (blk P)

/-- Deliveries of the first `k` reservations. -/
def Dp (P : Plan I) (k : ℕ) : ℕ := (((RL P).map (fun p => dlv p.2)).take k).sum

/-- Number of twos at indices `≥ i`. -/
def m2 (I : Inst) (i : ℕ) : ℕ := ((range I.n).filter (fun j => I.c j = 2 ∧ i ≤ j)).card

lemma dlv_pos (b : Bool) : 2 ≤ dlv b := by cases b <;> simp [dlv]
lemma dlv_le (b : Bool) : dlv b ≤ 5 := by cases b <;> simp [dlv]

lemma Dp_succ (P : Plan I) {k : ℕ} (hk : k < (RL P).length) :
    Dp P (k + 1) = Dp P k + dlv ((RL P)[k]).2 := by
  unfold Dp
  rw [List.take_add_one, List.sum_append, List.getElem?_eq_getElem (by simpa using hk)]
  simp

lemma Dp_total (P : Plan I) {k : ℕ} (hk : (RL P).length ≤ k) :
    Dp P k = (((RL P)).map (fun p => dlv p.2)).sum := by
  unfold Dp; rw [List.take_of_length_le (by simpa using hk)]

lemma Dp_mono (P : Plan I) {k k' : ℕ} (h : k ≤ k') : Dp P k ≤ Dp P k' := by
  unfold Dp
  apply List.Sublist.sum_le_sum _ (fun _ _ => Nat.zero_le _)
  exact List.take_sublist_take_left h

/-- Deliveries of the reservations of leaders in `[i, n)`. -/
lemma sum_blocks (P : Plan I) (φ : Bool → ℕ) {i : ℕ} (hi : i ≤ I.n) :
    (((dl i I.n).flatMap (blk P)).map (fun p => φ p.2)).sum =
      ∑ G ∈ Ico i I.n, (if P.lead G = G then ((types (tw P G)).map φ).sum else 0) := by
  rw [sum_map_flatMap, list_sum_dl _ hi]
  refine sum_congr rfl (fun G _ => ?_)
  unfold blk; split_ifs <;> simp [List.map_map, Function.comp_def]

/-- **Supply covers demand**: deliveries of the reservations of leaders `≥ i` are at least the twos at `≥ i`. -/
lemma supply_ge (P : Plan I) {i : ℕ} (hi : i ≤ I.n) :
    m2 I i ≤ (((dl i I.n).flatMap (blk P)).map (fun p => dlv p.2)).sum := by
  rw [sum_blocks P dlv hi]
  have hh := hall_supply P i (fun j => resvDeliv (tw P j)) (fun j _ => resvDeliv_ge _)
  refine le_trans ?_ (le_trans hh ?_)
  · apply le_of_eq; unfold m2; rfl
  · apply le_of_eq
    have hset : (leaders P).filter (fun j => i ≤ j) = (Ico i I.n).filter (fun G => P.lead G = G) := by
      ext j; simp only [leaders, mem_filter, mem_Ico, mem_range]; constructor
      · rintro ⟨⟨h1, h2⟩, h3⟩; exact ⟨⟨h3, h1⟩, h2⟩
      · rintro ⟨⟨h1, h2⟩, h3⟩; exact ⟨⟨h2, h3⟩, h1⟩
    rw [hset, sum_filter]
    refine sum_congr rfl (fun G _ => ?_)
    split_ifs <;> simp [types_dlv]

/-! ## Purchases by cut, prefix property -/

lemma m2_anti (I : Inst) {i i' : ℕ} (h : i ≤ i') : m2 I i' ≤ m2 I i := by
  unfold m2; apply card_le_card; intro j; simp only [mem_filter]; intro hj; exact ⟨hj.1, hj.2.1, by omega⟩

lemma RL_split (P : Plan I) {i : ℕ} (hi : i ≤ I.n) :
    RL P = (dl i I.n).flatMap (blk P) ++ (dl 0 i).flatMap (blk P) := by
  unfold RL; rw [dl_split hi, List.flatMap_append]

lemma Dp_prefix (P : Plan I) {i : ℕ} (hi : i ≤ I.n) :
    Dp P ((dl i I.n).flatMap (blk P)).length = ((((dl i I.n).flatMap (blk P))).map (fun p => dlv p.2)).sum := by
  unfold Dp; rw [RL_split P hi, List.map_append, List.take_left' (by simp)]

lemma exists_kb (P : Plan I) (i : ℕ) : ∃ k, m2 I i ≤ Dp P k :=
  ⟨((dl 0 I.n).flatMap (blk P)).length, by
    rw [Dp_prefix P (Nat.zero_le _)]; exact le_trans (m2_anti I (Nat.zero_le i)) (supply_ge P (Nat.zero_le _))⟩

/-- Number of reservations bought by cut `i`. -/
noncomputable def kb (P : Plan I) (i : ℕ) : ℕ := Nat.find (exists_kb P i)

lemma kb_spec (P : Plan I) (i : ℕ) : m2 I i ≤ Dp P (kb P i) := Nat.find_spec (exists_kb P i)

lemma kb_min (P : Plan I) (i : ℕ) {k : ℕ} (hk : k < kb P i) : Dp P k < m2 I i := by
  have := Nat.find_min (exists_kb P i) hk; omega

lemma kb_le_prefix (P : Plan I) {i : ℕ} (hi : i ≤ I.n) : kb P i ≤ ((dl i I.n).flatMap (blk P)).length :=
  Nat.find_min' _ (by rw [Dp_prefix P hi]; exact supply_ge P hi)

lemma mem_blk {P : Plan I} {G : ℕ} {p : ℕ × Bool} (h : p ∈ blk P G) : p.1 = G ∧ P.lead G = G := by
  unfold blk at h; split_ifs at h with hG
  · obtain ⟨b, -, rfl⟩ := List.mem_map.mp h; exact ⟨rfl, hG⟩
  · simp at h

/-- **Bought reservations belong to groups with maximum `≥ i`** (the FIFO covering property). -/
lemma bought_ge (P : Plan I) {i : ℕ} (hi : i ≤ I.n) {p : ℕ × Bool} (hp : p ∈ (RL P).take (kb P i)) :
    i ≤ p.1 ∧ p.1 < I.n ∧ P.lead p.1 = p.1 := by
  have h1 : List.Sublist ((RL P).take (kb P i)) ((RL P).take ((dl i I.n).flatMap (blk P)).length) :=
    List.take_sublist_take_left (kb_le_prefix P hi)
  have h2 : (RL P).take ((dl i I.n).flatMap (blk P)).length = (dl i I.n).flatMap (blk P) := by
    conv_lhs => rw [RL_split P hi]
    exact List.take_left' rfl
  have hp' := h1.subset hp
  rw [h2] at hp'
  obtain ⟨G, hG, hpG⟩ := List.mem_flatMap.mp hp'
  obtain ⟨rfl, hl⟩ := mem_blk hpG
  exact ⟨(mem_dl.mp hG).1, (mem_dl.mp hG).2, hl⟩

lemma mem_RL {P : Plan I} {p : ℕ × Bool} (hp : p ∈ RL P) : p.1 < I.n ∧ P.lead p.1 = p.1 := by
  obtain ⟨G, hG, hpG⟩ := List.mem_flatMap.mp hp
  obtain ⟨rfl, hl⟩ := mem_blk hpG
  exact ⟨(mem_dl.mp hG).2, hl⟩

/-! ## Group capacity -/

lemma sum_filter_list {α : Type} (l : List α) (q : α → Bool) (φ : α → ℕ) :
    ((l.filter q).map φ).sum = (l.map (fun x => if q x then φ x else 0)).sum := by
  induction l with
  | nil => simp
  | cons x l ih => by_cases h : q x <;> simp [List.filter_cons, h, ih]

/-- Total reservation units of group `G` in the list equal its packet units. -/
lemma resTot (P : Plan I) {G : ℕ} (hG : G < I.n) (hl : P.lead G = G) :
    (((RL P).filter (fun p => decide (p.1 = G))).map (fun p => szu p.2)).sum = ((types (tw P G)).map szu).sum := by
  rw [sum_filter_list, RL, sum_map_flatMap, list_sum_dl _ (Nat.zero_le _)]
  have : ∀ G' ∈ Ico 0 I.n, (((blk P G').map (fun x => if decide (x.1 = G) then szu x.2 else 0)).sum) =
      if G' = G then ((types (tw P G)).map szu).sum else 0 := by
    intro G' _
    unfold blk
    split_ifs with h1 h2 h2
    · subst h2; simp [List.map_map, Function.comp_def]
    · simp [List.map_map, Function.comp_def, h2]
    · subst h2; exact absurd hl h1
    · simp
  rw [sum_congr rfl this, sum_ite_eq']; simp [hG]

/-- Ordinary units of group `G` at indices `≥ i`. -/
def ordU (P : Plan I) (G i : ℕ) : ℕ := ∑ j ∈ (group P G).filter (fun j => i ≤ j ∧ I.c j ≠ 2), I.c j / 5

/-- Reservation units placed in group `G` by cut `i`. -/
noncomputable def resU (P : Plan I) (G i : ℕ) : ℕ :=
  ((((RL P).take (kb P i)).filter (fun p => decide (p.1 = G))).map (fun p => szu p.2)).sum

/-- Canonical alphabet: every size is 2 or a positive multiple of five at most 100. -/
def Canon (I : Inst) : Prop := ∀ j < I.n, I.c j = 2 ∨ (0 < I.c j ∧ I.c j % 5 = 0 ∧ I.c j ≤ 100)

/-- **Capacity**: a group's ordinary units plus all its reservation units fit in 20 units. -/
lemma group_fits (P : Plan I) (hW : I.W = 100) (hcan : Canon I) {G : ℕ} (hG : G < I.n) (hl : P.lead G = G) :
    ordU P G 0 + ((types (tw P G)).map szu).sum ≤ 20 := by
  have hcap := P.cap G hG
  rw [hW] at hcap
  -- split the group's load into ordinary items and twos
  have hsplit : ∑ i ∈ (range I.n).filter (fun i => P.lead i = G), I.c i =
      5 * ordU P G 0 + 2 * tw P G := by
    unfold ordU tw group
    rw [← sum_filter_add_sum_filter_not ((range I.n).filter (fun i => P.lead i = G)) (fun j => I.c j = 2)]
    have h2 : ∑ j ∈ ((range I.n).filter (fun i => P.lead i = G)).filter (fun j => I.c j = 2), I.c j =
        2 * (((range I.n).filter (fun i => P.lead i = G)).filter (fun j => I.c j = 2)).card := by
      rw [card_eq_sum_ones, mul_sum]; exact sum_congr rfl (fun j hj => by simp at hj; simp [hj.2])
    have h5 : ∑ j ∈ ((range I.n).filter (fun i => P.lead i = G)).filter (fun j => ¬ I.c j = 2), I.c j =
        5 * ∑ j ∈ ((range I.n).filter (fun i => P.lead i = G)).filter (fun j => 0 ≤ j ∧ I.c j ≠ 2), I.c j / 5 := by
      rw [mul_sum]
      have hs : ((range I.n).filter (fun i => P.lead i = G)).filter (fun j => ¬ I.c j = 2) =
          ((range I.n).filter (fun i => P.lead i = G)).filter (fun j => 0 ≤ j ∧ I.c j ≠ 2) := by
        ext j; simp
      rw [hs]
      refine sum_congr rfl (fun j hj => ?_)
      simp only [mem_filter, mem_range] at hj
      rcases hcan j hj.1.1 with h | ⟨-, h5, -⟩
      · exact absurd h hj.2.2
      · omega
    rw [h2, h5]; ring
  have hfit := resv_fits (t := tw P G) (R := 100 - 5 * ordU P G 0) ⟨20 - ordU P G 0, by omega⟩ (by omega)
  have := types_szu (tw P G)
  omega

/-- Units used in group `G` at cut `i`. -/
noncomputable def used (P : Plan I) (G i : ℕ) : ℕ := ordU P G i + resU P G i

lemma used_le (P : Plan I) (hW : I.W = 100) (hcan : Canon I) {G : ℕ} (hG : G < I.n) (hl : P.lead G = G)
    (i : ℕ) : used P G i ≤ 20 := by
  have h1 : ordU P G i ≤ ordU P G 0 := by
    unfold ordU; apply sum_le_sum_of_subset; intro j; simp only [mem_filter]; intro hj; exact ⟨hj.1, by omega, hj.2.2⟩
  have h2 : resU P G i ≤ ((types (tw P G)).map szu).sum := by
    rw [← resTot P hG hl]; unfold resU
    apply List.Sublist.sum_le_sum _ (fun _ _ => Nat.zero_le _)
    exact ((List.take_sublist _ _).filter _).map _
  have := group_fits P hW hcan hG hl
  unfold used; omega

/-! ## Relations between consecutive cuts -/

lemma m2_succ (I : Inst) {i : ℕ} (hi : i < I.n) : m2 I i = m2 I (i + 1) + (if I.c i = 2 then 1 else 0) := by
  unfold m2
  by_cases h2 : I.c i = 2
  · have : (range I.n).filter (fun j => I.c j = 2 ∧ i ≤ j) =
        insert i ((range I.n).filter (fun j => I.c j = 2 ∧ i + 1 ≤ j)) := by
      ext j; simp only [mem_filter, mem_range, mem_insert]; constructor
      · rintro ⟨h1, h3, h4⟩; by_cases hj : j = i
        · exact Or.inl hj
        · exact Or.inr ⟨h1, h3, by omega⟩
      · rintro (rfl | ⟨h1, h3, h4⟩)
        · exact ⟨hi, h2, le_rfl⟩
        · exact ⟨h1, h3, by omega⟩
    rw [this, card_insert_of_notMem (by simp)]; simp [h2]
  · have : (range I.n).filter (fun j => I.c j = 2 ∧ i ≤ j) = (range I.n).filter (fun j => I.c j = 2 ∧ i + 1 ≤ j) := by
      ext j; simp only [mem_filter, mem_range]; constructor
      · rintro ⟨h1, h3, h4⟩; refine ⟨h1, h3, ?_⟩; rcases Nat.eq_or_lt_of_le h4 with h | h
        · subst h; exact absurd h3 h2
        · omega
      · rintro ⟨h1, h3, h4⟩; exact ⟨h1, h3, by omega⟩
    rw [this]; simp [h2]

lemma kb_eq (P : Plan I) {i i' : ℕ} (h : m2 I i = m2 I i') : kb P i = kb P i' := by
  apply le_antisymm
  · exact Nat.find_min' _ (h ▸ kb_spec P i')
  · exact Nat.find_min' _ (h ▸ kb_spec P i)

lemma Dp_const (P : Plan I) {k : ℕ} (hk : (RL P).length ≤ k) : Dp P k = Dp P (RL P).length := by
  rw [Dp_total P hk, Dp_total P le_rfl]

/-- Covered two: the purchases do not change. -/
lemma kb_covered (P : Plan I) {i : ℕ} (hm : m2 I i = m2 I (i + 1) + 1)
    (hc : m2 I (i + 1) < Dp P (kb P (i + 1))) : kb P i = kb P (i + 1) := by
  apply le_antisymm
  · exact Nat.find_min' _ (by rw [hm]; omega)
  · exact Nat.find_min' _ (le_trans (by omega) (kb_spec P i))

/-- Uncovered two: exactly one more reservation is bought, and it exists. -/
lemma kb_buy (P : Plan I) {i : ℕ} (hm : m2 I i = m2 I (i + 1) + 1)
    (hc : Dp P (kb P (i + 1)) = m2 I (i + 1)) :
    kb P (i + 1) < (RL P).length ∧ kb P i = kb P (i + 1) + 1 := by
  have hlen : kb P (i + 1) < (RL P).length := by
    by_contra hlt; push Not at hlt
    have h1 := kb_spec P i
    have h2 : Dp P (kb P i) ≤ Dp P (kb P (i + 1)) := by
      rcases le_total (kb P i) (kb P (i + 1)) with h | h
      · exact Dp_mono P h
      · rw [Dp_const P (le_trans hlt h), Dp_const P hlt]
    omega
  refine ⟨hlen, le_antisymm ?_ ?_⟩
  · exact Nat.find_min' _ (by rw [Dp_succ P hlen]; have := dlv_pos ((RL P)[kb P (i + 1)]).2; omega)
  · by_contra hlt; push Not at hlt
    have h1 := kb_spec P i
    have h2 := Dp_mono P (show kb P i ≤ kb P (i + 1) by omega)
    omega

lemma credit_le4 (P : Plan I) (i : ℕ) : Dp P (kb P i) - m2 I i ≤ 4 := by
  rcases Nat.eq_zero_or_pos (kb P i) with h | h
  · rw [h]; simp [Dp]
  · have hlt := kb_min P i (show kb P i - 1 < kb P i by omega)
    rcases Nat.lt_or_ge (kb P i - 1) (RL P).length with hl | hl
    · have := Dp_succ P hl
      rw [show kb P i - 1 + 1 = kb P i by omega] at this
      have := dlv_le ((RL P)[kb P i - 1]).2
      omega
    · have := Dp_const P hl
      have := Dp_const P (show (RL P).length ≤ kb P i by omega)
      omega

/-- Take one more element: the list grows by `RL[k]`. -/
lemma take_succ_RL (P : Plan I) {k : ℕ} (hk : k < (RL P).length) :
    (RL P).take (k + 1) = (RL P).take k ++ [(RL P)[k]] := by
  rw [List.take_add_one, List.getElem?_eq_getElem hk]; rfl

/-! ## Closed-form states -/

open Classical in
/-- Group `G` is open at cut `i`: it has an ordinary item at `≥ i` or a reservation bought by cut `i`. -/
def isOpen (P : Plan I) (i G : ℕ) : Prop :=
  (∃ j ∈ group P G, i ≤ j ∧ I.c j ≠ 2) ∨ (∃ p ∈ (RL P).take (kb P i), p.1 = G)

open Classical in
noncomputable def openSet (P : Plan I) (i : ℕ) : Finset ℕ := (leaders P).filter (isOpen P i)

/-- The state of the reservation path at cut `i`. -/
noncomputable def cst (P : Plan I) (i : ℕ) : SState :=
  ⟨((openSet P i).card : ℤ) - V I i, Dp P (kb P i) - m2 I i,
   (openSet P i).val.map (fun G => 20 - used P G i),
   (((RL P).take (kb P i)).filter (fun p => !p.2)).length⟩

lemma used_zero (P : Plan I) {i G : ℕ} (h : ¬ isOpen P i G) : used P G i = 0 := by
  unfold isOpen at h; push Not at h
  unfold used ordU resU
  have h1 : (group P G).filter (fun j => i ≤ j ∧ I.c j ≠ 2) = ∅ := by
    ext j; simp only [mem_filter, Finset.notMem_empty, iff_false, not_and]
    intro hj hij; simpa using h.1 j hj hij
  have h2 : ((RL P).take (kb P i)).filter (fun p => decide (p.1 = G)) = [] := by
    rw [List.filter_eq_nil_iff]; intro p hp; simpa using h.2 p hp
  rw [h1, h2]; simp

lemma map_update {s : Finset ℕ} {f g : ℕ → ℕ} {G : ℕ} (hG : G ∈ s) (hfg : ∀ x ∈ s, x ≠ G → g x = f x) :
    s.val.map g = (g G) ::ₘ ((s.val.map f).erase (f G)) := by
  have hs : s.val = G ::ₘ (s.erase G).val := by
    rw [Finset.erase_val, Multiset.cons_erase (Finset.mem_val.mpr hG)]
  rw [hs, Multiset.map_cons, Multiset.map_cons, Multiset.erase_cons_head]
  congr 1
  apply Multiset.map_congr rfl
  intro x hx
  have hx' := Finset.mem_erase.mp (Finset.mem_val.mp hx)
  exact hfg x hx'.2 hx'.1

lemma map_insert {s : Finset ℕ} {f g : ℕ → ℕ} {G : ℕ} (hG : G ∉ s) (hfg : ∀ x ∈ s, g x = f x) :
    (insert G s).val.map g = (g G) ::ₘ (s.val.map f) := by
  rw [Finset.insert_val_of_notMem hG, Multiset.map_cons]
  congr 1
  exact Multiset.map_congr rfl (fun x hx => hfg x (Finset.mem_val.mp hx))

/-- **Generic step.** If at item `i` exactly one group `Gs` (a leader) may become open, every group's usage is
unchanged except `Gs`'s which grows by `x`, and credit/waste change by a legal choice, the closed-form states are
related by a legal `Step` (a placement if `Gs` was open, an opening otherwise). -/
lemma step_generic (P : Plan I) (hW : I.W = 100) (hcan : Canon I) {i : ℕ} (hi : i < I.n) {a x Gs : ℕ}
    (hGs : Gs ∈ leaders P)
    (hopen : ∀ G, isOpen P i G ↔ isOpen P (i + 1) G ∨ G = Gs)
    (hused : ∀ G, used P G i = used P G (i + 1) + if Gs = G then x else 0)
    (hch : Choice a (cst P (i + 1)).c (cst P (i + 1)).w x (cst P i).c (cst P i).w) :
    Step ((V I i : ℤ) - V I (i + 1)) a (cst P (i + 1)) (cst P i) := by
  classical
  have hGsn : Gs < I.n ∧ P.lead Gs = Gs := by simpa [leaders] using hGs
  have hset : openSet P i = insert Gs (openSet P (i + 1)) := by
    ext G; simp only [openSet, mem_filter, mem_insert, hopen]
    constructor
    · rintro ⟨hl, h | rfl⟩
      · exact Or.inr ⟨hl, h⟩
      · exact Or.inl rfl
    · rintro (rfl | ⟨hl, h⟩)
      · exact ⟨hGs, Or.inr rfl⟩
      · exact ⟨hl, Or.inl h⟩
  have hle := used_le P hW hcan hGsn.1 hGsn.2 i
  have hother : ∀ G, G ≠ Gs → used P G i = used P G (i + 1) := by
    intro G hG; rw [hused G]; simp [Ne.symm hG]
  have hGsu : used P Gs i = used P Gs (i + 1) + x := by rw [hused Gs]; simp
  by_cases hin : Gs ∈ openSet P (i + 1)
  · -- placement into the room of `Gs`
    have hset' : openSet P i = openSet P (i + 1) := by rw [hset, insert_eq_of_mem hin]
    have hR : (cst P i).R = (20 - used P Gs (i + 1) - x) ::ₘ ((cst P (i + 1)).R.erase (20 - used P Gs (i + 1))) := by
      simp only [cst]
      rw [hset', map_update hin (fun G _ hG => by rw [hother G hG])]
      congr 1; omega
    have hy : 20 - used P Gs (i + 1) ∈ (cst P (i + 1)).R := by
      simp only [cst]; exact Multiset.mem_map_of_mem _ (Finset.mem_val.mpr hin)
    have hs := Step.place (r := (V I i : ℤ) - V I (i + 1)) (cst P (i + 1)) x (cst P i).c (cst P i).w
      (20 - used P Gs (i + 1)) hch hy (by omega)
    convert hs using 1
    cases h : cst P i with
    | mk e c R w =>
      rw [h] at hR
      simp only [SState.mk.injEq, and_true, true_and]
      refine ⟨?_, hR⟩
      have he : e = (cst P i).e := by rw [h]
      rw [he]; simp only [cst]; rw [hset']; ring
  · -- opening a new group for `Gs`
    have hz : used P Gs (i + 1) = 0 := used_zero P (by
      intro ho; exact hin (by simp [openSet, mem_filter]; exact ⟨hGs, ho⟩))
    have hR : (cst P i).R = (20 - x) ::ₘ (cst P (i + 1)).R := by
      simp only [cst]
      rw [hset, map_insert hin (fun G hG => by
        rw [hother G (by rintro rfl; exact hin hG)])]
      congr 1; omega
    have hs := Step.openG (r := (V I i : ℤ) - V I (i + 1)) (cst P (i + 1)) x (cst P i).c (cst P i).w hch
    convert hs using 1
    cases h : cst P i with
    | mk e c R w =>
      rw [h] at hR
      simp only [SState.mk.injEq, and_true, true_and]
      refine ⟨?_, hR⟩
      have he : e = (cst P i).e := by rw [h]
      rw [he]; simp only [cst]; rw [hset, card_insert_of_notMem hin]; push_cast; ring

/-! ## The three item cases -/

lemma ordU_succ (P : Plan I) {i G : ℕ} (hi : i < I.n) :
    ordU P G i = ordU P G (i + 1) + if P.lead i = G ∧ I.c i ≠ 2 then I.c i / 5 else 0 := by
  classical
  unfold ordU
  by_cases h : P.lead i = G ∧ I.c i ≠ 2
  · have : (group P G).filter (fun j => i ≤ j ∧ I.c j ≠ 2) =
        insert i ((group P G).filter (fun j => i + 1 ≤ j ∧ I.c j ≠ 2)) := by
      ext j; simp only [group, mem_filter, mem_range, mem_insert]; constructor
      · rintro ⟨⟨h1, h2⟩, h3, h4⟩; by_cases hj : j = i
        · exact Or.inl hj
        · exact Or.inr ⟨⟨h1, h2⟩, by omega, h4⟩
      · rintro (rfl | ⟨⟨h1, h2⟩, h3, h4⟩)
        · exact ⟨⟨hi, h.1⟩, le_rfl, h.2⟩
        · exact ⟨⟨h1, h2⟩, by omega, h4⟩
    rw [this, sum_insert (by simp), if_pos h, add_comm]
  · have : (group P G).filter (fun j => i ≤ j ∧ I.c j ≠ 2) = (group P G).filter (fun j => i + 1 ≤ j ∧ I.c j ≠ 2) := by
      ext j; simp only [group, mem_filter, mem_range]; constructor
      · rintro ⟨⟨h1, h2⟩, h3, h4⟩; refine ⟨⟨h1, h2⟩, ?_, h4⟩
        rcases Nat.eq_or_lt_of_le h3 with h5 | h5
        · subst h5; exact absurd ⟨h2, h4⟩ h
        · omega
      · rintro ⟨⟨h1, h2⟩, h3, h4⟩; exact ⟨⟨h1, h2⟩, by omega, h4⟩
    rw [this, if_neg h, add_zero]

lemma isOpen_ord_part (P : Plan I) {i G : ℕ} (h2 : I.c i = 2) :
    (∃ j ∈ group P G, i ≤ j ∧ I.c j ≠ 2) ↔ (∃ j ∈ group P G, i + 1 ≤ j ∧ I.c j ≠ 2) := by
  constructor
  · rintro ⟨j, hj, h1, h3⟩; refine ⟨j, hj, ?_, h3⟩
    rcases Nat.eq_or_lt_of_le h1 with h | h
    · subst h; exact absurd h2 h3
    · omega
  · rintro ⟨j, hj, h1, h3⟩; exact ⟨j, hj, by omega, h3⟩

/-- Ordinary item. -/
lemma step_ord (P : Plan I) (hW : I.W = 100) (hcan : Canon I) {i : ℕ} (hi : i < I.n) (hci : I.c i ≠ 2) :
    Step ((V I i : ℤ) - V I (i + 1)) (I.c i) (cst P (i + 1)) (cst P i) := by
  have hm : m2 I i = m2 I (i + 1) := by rw [m2_succ I hi]; simp [hci]
  have hk := kb_eq P hm
  have hl := lead_mem_leaders P hi
  have hcanon := (hcan i hi).resolve_left hci
  apply step_generic P hW hcan hi hl (x := I.c i / 5)
  · intro G
    unfold isOpen; rw [hk]
    constructor
    · rintro (⟨j, hj, h1, h3⟩ | h)
      · rcases Nat.eq_or_lt_of_le h1 with h | h
        · subst h; right; simp [group] at hj; exact hj.2.symm
        · exact Or.inl (Or.inl ⟨j, hj, by omega, h3⟩)
      · exact Or.inl (Or.inr h)
    · rintro ((⟨j, hj, h1, h3⟩ | h) | rfl)
      · exact Or.inl ⟨j, hj, by omega, h3⟩
      · exact Or.inr h
      · exact Or.inl ⟨i, by simp [group, hi], le_rfl, hci⟩
  · intro G
    unfold used resU
    rw [ordU_succ P hi, hk]
    by_cases hG : P.lead i = G <;> simp [hG, hci]; ring
  · simp only [cst]; rw [hk, hm]
    unfold Choice; left; exact ⟨hci, hcanon.1, hcanon.2.1, hcanon.2.2, rfl, rfl, rfl⟩

/-- Covered two: only the credit falls. -/
lemma step_covered (P : Plan I) {i : ℕ} (hi : i < I.n) (hci : I.c i = 2)
    (hcov : m2 I (i + 1) < Dp P (kb P (i + 1))) :
    Step ((V I i : ℤ) - V I (i + 1)) (I.c i) (cst P (i + 1)) (cst P i) := by
  classical
  have hm : m2 I i = m2 I (i + 1) + 1 := by rw [m2_succ I hi]; simp [hci]
  have hk := kb_covered P hm hcov
  have hset : openSet P i = openSet P (i + 1) := by
    ext G; simp only [openSet, mem_filter, isOpen, isOpen_ord_part P hci, hk]
  have hused : ∀ G, used P G i = used P G (i + 1) := by
    intro G; unfold used resU; rw [ordU_succ P hi, hk]; simp [hci]
  have hs := Step.covered (r := (V I i : ℤ) - V I (i + 1)) (cst P (i + 1)) hci (by simp only [cst]; omega)
  convert hs using 1
  simp only [cst, SState.mk.injEq]
  refine ⟨by rw [hset]; ring, by rw [hk, hm]; omega, ?_, by rw [hk]⟩
  rw [hset]; exact Multiset.map_congr rfl (fun G _ => by rw [hused G])

/-- Uncovered two: buy the next reservation in the FIFO list. -/
lemma step_buy (P : Plan I) (hW : I.W = 100) (hcan : Canon I) {i : ℕ} (hi : i < I.n) (hci : I.c i = 2)
    (heq : Dp P (kb P (i + 1)) = m2 I (i + 1)) :
    Step ((V I i : ℤ) - V I (i + 1)) (I.c i) (cst P (i + 1)) (cst P i) := by
  classical
  have hm : m2 I i = m2 I (i + 1) + 1 := by rw [m2_succ I hi]; simp [hci]
  obtain ⟨hlen, hk⟩ := kb_buy P hm heq
  obtain ⟨k, hkdef⟩ : ∃ k, kb P (i + 1) = k := ⟨_, rfl⟩
  rw [hkdef] at hlen hk heq
  obtain ⟨q, hq⟩ : ∃ q, (RL P)[k] = q := ⟨_, rfl⟩
  have hqmem : q ∈ RL P := hq ▸ List.getElem_mem hlen
  have hql := mem_RL hqmem
  have hGs : q.1 ∈ leaders P := by simp [leaders]; exact hql
  have htake : (RL P).take (k + 1) = (RL P).take k ++ [q] := by rw [take_succ_RL P hlen, hq]
  have hDp : Dp P (k + 1) = Dp P k + dlv q.2 := by rw [Dp_succ P hlen, hq]
  apply step_generic P hW hcan hi hGs (x := szu q.2)
  · intro G
    unfold isOpen
    rw [isOpen_ord_part P hci, hk, hkdef, htake]
    simp only [List.mem_append, List.mem_singleton]
    constructor
    · rintro (h | ⟨p, hp | rfl, hpG⟩)
      · exact Or.inl (Or.inl h)
      · exact Or.inl (Or.inr ⟨p, hp, hpG⟩)
      · exact Or.inr hpG.symm
    · rintro ((h | ⟨p, hp, hpG⟩) | rfl)
      · exact Or.inl h
      · exact Or.inr ⟨p, Or.inl hp, hpG⟩
      · exact Or.inr ⟨q, Or.inr rfl, rfl⟩
  · intro G
    unfold used resU
    rw [ordU_succ P hi, hk, hkdef, htake, List.filter_append, List.map_append, List.sum_append]
    by_cases hG : q.1 = G
    · simp [hG, hci]; ring
    · simp [hG, hci]
  · simp only [cst]
    rw [hk, hkdef, htake, hDp, hm, heq]
    rcases hq2 : q.2 with _ | _
    · unfold Choice; right
      refine ⟨hci, by omega, Or.inl ⟨by simp [szu], by simp [dlv], ?_⟩⟩
      simp [List.filter_append, hq2]
    · unfold Choice; right
      refine ⟨hci, by omega, Or.inr ⟨by simp [szu], by simp [dlv], ?_⟩⟩
      simp [List.filter_append, hq2]

/-! ## The path, its excess bound, and the volume data -/

/-- Rises as integers. -/
def riseZ (I : Inst) (i : ℕ) : ℤ := (V I i : ℤ) - V I (i + 1)

/-- Volume slack in pounds. -/
def slackZ (I : Inst) (i : ℕ) : ℤ := 100 * (V I i : ℤ) - S I i

lemma S_n (I : Inst) : S I I.n = 0 := by
  unfold S; rw [Finset.sum_eq_zero]; intro j hj; simp at hj; omega

lemma step_all (P : Plan I) (hW : I.W = 100) (hcan : Canon I) {i : ℕ} (hi : i < I.n) :
    Step (riseZ I i) (I.c i) (cst P (i + 1)) (cst P i) := by
  unfold riseZ
  by_cases hci : I.c i = 2
  · by_cases hcov : m2 I (i + 1) < Dp P (kb P (i + 1))
    · exact step_covered P hi hci hcov
    · exact step_buy P hW hcan hi hci (by have := kb_spec P (i + 1); omega)
  · exact step_ord P hW hcan hi hci

lemma cst_start (P : Plan I) (hW : I.W = 100) : cst P I.n = ⟨0, 0, 0, 0⟩ := by
  classical
  have hm : m2 I I.n = 0 := by
    unfold m2; rw [card_eq_zero]; ext j; simp; omega
  have hk : kb P I.n = 0 := by
    apply le_antisymm (Nat.find_min' _ (by rw [hm]; exact Nat.zero_le _)) (Nat.zero_le _)
  have hV : V I I.n = 0 := by unfold V; rw [S_n, hW]
  have hset : openSet P I.n = ∅ := by
    ext G; simp only [openSet, mem_filter, Finset.notMem_empty, iff_false, not_and, isOpen, hk]
    intro _; push Not
    refine ⟨fun j hj h => ?_, by simp⟩
    simp [group] at hj; omega
  simp only [cst, hset, hk, hm, hV]
  simp [Dp]

/-- **The reservation path of a plan.** -/
noncomputable def planPath (P : Plan I) (hW : I.W = 100) (hcan : Canon I) : CPath I.n I.c (riseZ I) where
  st := cst P
  start := cst_start P hW
  step := fun i hi => step_all P hW hcan hi

/-- **Conversion bound**: the path's excess never exceeds the plan's (`B_t(π) ≤ B_t(P)`). -/
theorem planPath_exc (P : Plan I) (hW : I.W = 100) (hcan : Canon I) (t : ℕ) :
    ((planPath P hW hcan).st t).e ≤ exc P t := by
  classical
  show ((openSet P t).card : ℤ) - V I t ≤ exc P t
  unfold exc
  have hsub : openSet P t ⊆ (leaders P).filter (fun j => t ≤ j) := by
    intro G hG
    simp only [openSet, mem_filter] at hG ⊢
    refine ⟨hG.1, ?_⟩
    rcases hG.2 with ⟨j, hj, h1, -⟩ | ⟨p, hp, rfl⟩
    · simp [group] at hj; rw [← hj.2]; exact le_trans h1 (P.le_lead j hj.1)
    · rcases Nat.lt_or_ge I.n t with ht | ht
      · exfalso
        have hm : m2 I t = 0 := by unfold m2; rw [card_eq_zero]; ext j; simp; omega
        have hk : kb P t = 0 := Nat.le_zero.mp (Nat.find_min' _ (by rw [hm]; exact Nat.zero_le _))
        rw [hk] at hp; simp at hp
      · exact (bought_ge P ht hp).1
  have := card_le_card hsub
  unfold B; push_cast; omega

/-- **Volume data** of a canonical instance with `W = 100`. -/
theorem vol_canonical (hW : I.W = 100) (hcan : Canon I) : Vol I.n I.c (riseZ I) (slackZ I) where
  s_n := by unfold slackZ; rw [S_n]; unfold V; rw [S_n, hW]; simp
  s_step := by
    intro i hi
    unfold slackZ riseZ
    rw [S_succ hi]; push_cast; ring
  s_range := by
    intro i _
    unfold slackZ V; rw [hW]
    constructor <;> omega

end Santa
