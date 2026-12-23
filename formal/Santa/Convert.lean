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

end Santa
