/-
Stage 2 · Abstract last-return theorem (core of `research/A2e/certificate.md`, Sections 3–5).

Cuts are `0, …, n`; cut `i < n` is reached after processing item `i`; cut `n` is the empty start.
All prices are integers. Nothing here depends on the packing details: those enter only through the
abstract hypotheses `H_start`, `H_seed`, `H_step`, `H_keep` of `last_return`, which are exactly the
obligations the implementation (expansion with reductions, return seeds, tests, minimisation) must meet.
-/
import Mathlib

namespace Santa.LastReturn

/-! ## Data: incumbent profile, ceilings and lookahead functions -/

/-- Fixed data of a run. `u` position weights, `b` incumbent excess, `r` volume rises, `zs j` = "volume slack
is zero at cut j", `C` clean ceiling, `J` paid ceiling, `g` growth allowance of `J`, `A` the band. -/
structure Data where
  n : ℕ
  u : ℕ → ℤ
  b : ℕ → ℤ
  r : ℕ → ℤ
  zs : ℕ → Bool
  C : ℕ → ℤ
  J : ℕ → ℤ
  g : ℕ → ℤ
  A : ℤ

variable (D : Data)

/-- Projected minimal next excess. -/
def tp (j : ℕ) (e : ℤ) : ℤ := max 0 (e - D.r j)

/-- Projected minimal next excess for paid paths (zero slack forces positive excess). -/
def tq (j : ℕ) (e : ℤ) : ℤ := max (tp D j e) (if D.zs j then 1 else 0)

/-- Clean lookahead `h` (certificate eq. before (2)), with base `A − C_0`. -/
def h : ℕ → ℤ → ℤ
  | 0, _ => D.A - D.C 0
  | j + 1, e => max (D.A - D.C (j + 1)) (D.u j * (tp D j e - D.b j) + h j (tp D j e))

/-- Paid lookahead `f`. -/
def f : ℕ → ℤ → ℤ
  | 0, _ => 0
  | j + 1, e => max 0 (D.u j * (tq D j e - D.b j) - D.g j + f j (tq D j e))

variable {D}

lemma tp_mono {j : ℕ} {e e' : ℤ} (h : e ≤ e') : tp D j e ≤ tp D j e' := by
  unfold tp; omega

lemma tq_mono {j : ℕ} {e e' : ℤ} (h : e ≤ e') : tq D j e ≤ tq D j e' := by
  unfold tq; have := tp_mono (D := D) (j := j) h; omega

/-- `h` is nondecreasing in the excess (needs nonnegative weights). -/
theorem h_mono (hu : ∀ i, 0 ≤ D.u i) : ∀ i : ℕ, ∀ {e e' : ℤ}, e ≤ e' → h D i e ≤ h D i e'
  | 0, _, _, _ => le_rfl
  | j + 1, e, e', hee => by
    simp only [h]
    have h1 := tp_mono (D := D) (j := j) hee
    have h2 := h_mono hu j h1
    have h3 : D.u j * (tp D j e - D.b j) ≤ D.u j * (tp D j e' - D.b j) :=
      mul_le_mul_of_nonneg_left (by omega) (hu j)
    exact max_le_max le_rfl (by omega)

/-- `f` is nondecreasing in the excess. -/
theorem f_mono (hu : ∀ i, 0 ≤ D.u i) : ∀ i : ℕ, ∀ {e e' : ℤ}, e ≤ e' → f D i e ≤ f D i e'
  | 0, _, _, _ => le_rfl
  | j + 1, e, e', hee => by
    simp only [f]
    have h1 := tq_mono (D := D) (j := j) hee
    have h2 := f_mono hu j h1
    have h3 : D.u j * (tq D j e - D.b j) ≤ D.u j * (tq D j e' - D.b j) :=
      mul_le_mul_of_nonneg_left (by omega) (hu j)
    exact max_le_max le_rfl (by omega)

/-! ## Real paths -/

/-- A real (physical reservation) path, described by its excess, class and price at each cut. The
hypotheses are the model facts it must satisfy; Stage 3 derives them for the canonical problem. -/
structure RealPath (D : Data) where
  e : ℕ → ℤ
  paid : ℕ → Bool
  d : ℕ → ℤ
  d_start : d D.n = 0
  d_step : ∀ i < D.n, d i = d (i + 1) + D.u i * (e i - D.b i)
  e_nonneg : ∀ i ≤ D.n, 0 ≤ e i
  /-- excess can fall by at most the rise -/
  e_lb : ∀ j < D.n, tp D j (e (j + 1)) ≤ e j
  /-- a paid path has positive excess at zero slack -/
  e_lb_paid : ∀ j < D.n, paid j = true → tq D j (e (j + 1)) ≤ e j
  /-- class changes only from clean to paid -/
  paid_mono : ∀ i < D.n, paid (i + 1) = true → paid i = true

/-- Active ceiling of a path at cut `i`. -/
def Θ (D : Data) (π : RealPath D) (i : ℕ) : ℤ := if π.paid i then D.J i else D.C i

/-- **Lookahead inequality (2), clean form.** A path inside `C` on all cuts `≤ i` passes the `h` test at `i`. -/
theorem lookahead_h (hu : ∀ i, 0 ≤ D.u i) (π : RealPath D) :
    ∀ i ≤ D.n, (∀ m ≤ i, π.d m ≤ D.C m) → π.d i + h D i (π.e i) ≤ D.A
  | 0, _, hin => by simp only [h]; have := hin 0 le_rfl; omega
  | j + 1, hj, hin => by
    simp only [h]
    have hjn : j < D.n := by omega
    have ih := lookahead_h hu π j (by omega) (fun m hm => hin m (by omega))
    have hlb := π.e_lb j hjn
    have hmono := h_mono hu j hlb
    have hstep := π.d_step j hjn
    have hc : D.u j * (tp D j (π.e (j + 1)) - D.b j) ≤ D.u j * (π.e j - D.b j) :=
      mul_le_mul_of_nonneg_left (by omega) (hu j)
    have h0 := hin (j + 1) le_rfl
    rcases le_total (D.A - D.C (j + 1))
        (D.u j * (tp D j (π.e (j + 1)) - D.b j) + h D j (tp D j (π.e (j + 1)))) with hm | hm
    · rw [max_eq_right hm]; linarith
    · rw [max_eq_left hm]; linarith

/-- **Lookahead inequality (2), paid form.** A paid path inside `J` on all cuts `≤ i` passes the `f` test,
provided `J_j ≤ J_{j+1} + g_j`. -/
theorem lookahead_f (hu : ∀ i, 0 ≤ D.u i) (hJg : ∀ j, D.J j ≤ D.J (j + 1) + D.g j) (π : RealPath D) :
    ∀ i ≤ D.n, π.paid i = true → (∀ m ≤ i, π.d m ≤ D.J m) → π.d i + f D i (π.e i) ≤ D.J i
  | 0, _, _, hin => by simp only [f]; have := hin 0 le_rfl; omega
  | j + 1, hj, hp, hin => by
    simp only [f]
    have hjn : j < D.n := by omega
    have hpj := π.paid_mono j hjn hp
    have ih := lookahead_f hu hJg π j (by omega) hpj (fun m hm => hin m (by omega))
    have hlb := π.e_lb_paid j hjn hpj
    have hmono := f_mono hu j hlb
    have hstep := π.d_step j hjn
    have hc : D.u j * (tq D j (π.e (j + 1)) - D.b j) ≤ D.u j * (π.e j - D.b j) :=
      mul_le_mul_of_nonneg_left (by omega) (hu j)
    have h0 := hin (j + 1) le_rfl
    have hg := hJg j
    rcases le_total 0
        (D.u j * (tq D j (π.e (j + 1)) - D.b j) - D.g j + f D j (tq D j (π.e (j + 1)))) with hm | hm
    · rw [max_eq_right hm]; linarith
    · rw [max_eq_left hm]; linarith

/-! ## Return arithmetic -/

/-- Ceiling used to price a seed at a return into class `p` at step `i` (the previous ceiling of that class). -/
def seedBase (D : Data) (p : Bool) (i : ℕ) : ℤ := if p then D.J (i + 1) else D.C (i + 1)

/-- **Return arithmetic.** If a path is outside at cut `i+1` and inside at cut `i`, then (a) the seed price
`seedBase + 1 + u_i (e_i − b_i)` is at most `d_i`, and (b) `e_i < b_i`, or `e_i = b_i` and a ceiling can rise. -/
theorem return_arith (hu1 : ∀ i, 1 ≤ D.u i) (hJC : ∀ i, D.J i ≤ D.C i)
    (hJg : ∀ j, D.J j ≤ D.J (j + 1) + D.g j) (hg1 : ∀ j, D.g j ≤ 1) (hCrise : ∀ j, D.C j ≤ D.C (j + 1) + 1)
    (π : RealPath D) {i : ℕ} (hi : i < D.n)
    (hout : Θ D π (i + 1) < π.d (i + 1)) (hin : π.d i ≤ Θ D π i) :
    seedBase D (π.paid i) i + 1 + D.u i * (π.e i - D.b i) ≤ π.d i ∧
      (π.e i < D.b i ∨ (π.e i = D.b i ∧ (D.C (i + 1) < D.C i ∨ D.g i = 1))) := by
  have hstep := π.d_step i hi
  -- the class-specific previous ceiling is at most the active ceiling at i+1
  have hbase : seedBase D (π.paid i) i ≤ Θ D π (i + 1) := by
    unfold seedBase Θ
    cases hpi : π.paid i <;> cases hpi1 : π.paid (i + 1) <;> simp
    · have := π.paid_mono i hi hpi1; rw [hpi] at this; exact absurd this (by simp)
    · exact hJC (i + 1)
  refine ⟨by linarith, ?_⟩
  -- charge bound
  have hcharge : D.u i * (π.e i - D.b i) ≤ Θ D π i - seedBase D (π.paid i) i - 1 := by linarith
  have hu := hu1 i
  rcases lt_trichotomy (π.e i) (D.b i) with hlt | heq | hgt
  · exact Or.inl hlt
  · right; refine ⟨heq, ?_⟩
    rw [heq, sub_self, mul_zero] at hcharge
    unfold Θ seedBase at hcharge
    cases hpi : π.paid i <;> simp [hpi] at hcharge
    · left; linarith
    · right; have := hJg i; have := hg1 i; linarith
  · exfalso
    have hpos : D.u i ≤ D.u i * (π.e i - D.b i) := by
      have : (1 : ℤ) ≤ π.e i - D.b i := by omega
      nlinarith
    unfold Θ seedBase at hcharge
    cases hpi : π.paid i <;> simp [hpi] at hcharge
    · have := hCrise i; linarith
    · have := hJg i; have := hg1 i; linarith

/-! ## The relaxed computation and the main theorem -/

/-- An abstract relaxed computation: generated sets `Gen i` (expansions of `T (i+1)` plus seeds, before the
tests) and retained tables `T i`, over an arbitrary key type with an excess and a class. -/
structure Relaxed (D : Data) where
  Key : Type
  exc : Key → ℤ
  cls : Key → Bool
  Gen : ℕ → Set (Key × ℤ)
  T : ℕ → Set (Key × ℤ)

/-- **Last-return theorem.** Fix a real path `π` and a predicate `Follows i σ` ("key σ at cut i can carry the
rest of π": for the canonical problem, its rooms dominate π's rooms). Under the four implementation
obligations, either `π` ends outside (so `d_0 ≥ J_0 + 1`) or the final table holds a price `≤ d_0`. -/
theorem last_return
    (hu1 : ∀ i, 1 ≤ D.u i) (hJC : ∀ i, D.J i ≤ D.C i)
    (hJg : ∀ j, D.J j ≤ D.J (j + 1) + D.g j) (hg1 : ∀ j, D.g j ≤ 1)
    (hCrise : ∀ j, D.C j ≤ D.C (j + 1) + 1)
    (R : Relaxed D) (π : RealPath D) (Follows : ℕ → R.Key → Prop)
    -- the empty start represents every path at cut n
    (H_start : ∃ σ, (σ, (0 : ℤ)) ∈ R.T D.n ∧ Follows D.n σ ∧ R.exc σ ≤ π.e D.n ∧ R.cls σ = π.paid D.n)
    -- seeds: for every admissible post-step excess a single-room seed is generated at the class-specific price
    (H_seed : ∀ i < D.n, 0 ≤ π.e i →
      (π.e i < D.b i ∨ (π.e i = D.b i ∧ (D.C (i + 1) < D.C i ∨ D.g i = 1))) →
      ∃ σ, (σ, seedBase D (π.paid i) i + 1 + D.u i * (π.e i - D.b i)) ∈ R.Gen i ∧
        Follows i σ ∧ R.exc σ ≤ π.e i ∧ R.cls σ = π.paid i)
    -- expansion (with dominance, exact fill and merges) preserves a representative at no higher price
    (H_step : ∀ i < D.n, ∀ σ p, (σ, p) ∈ R.T (i + 1) → Follows (i + 1) σ → R.exc σ ≤ π.e (i + 1) →
      R.cls σ = π.paid (i + 1) →
      ∃ σ' p', (σ', p') ∈ R.Gen i ∧ Follows i σ' ∧ R.exc σ' ≤ π.e i ∧ R.cls σ' = π.paid i ∧
        p' ≤ p + D.u i * (R.exc σ' - D.b i))
    -- tests and minimisation: a generated pair passing both tests survives at no higher price
    (H_keep : ∀ i < D.n, ∀ σ p, (σ, p) ∈ R.Gen i → p + h D i (R.exc σ) ≤ D.A →
      (R.cls σ = true → p + f D i (R.exc σ) ≤ D.J i) → ∃ p' ≤ p, (σ, p') ∈ R.T i) :
    D.J 0 + 1 ≤ π.d 0 ∨ ∃ σ p, (σ, p) ∈ R.T 0 ∧ p ≤ π.d 0 := by
  classical
  have hu : ∀ i, 0 ≤ D.u i := fun i => le_trans zero_le_one (hu1 i)
  -- invariant at a cut
  let Inv : ℕ → Prop := fun m =>
    ∃ σ p, (σ, p) ∈ R.T m ∧ Follows m σ ∧ R.exc σ ≤ π.e m ∧ R.cls σ = π.paid m ∧ p ≤ π.d m
  let inside : ℕ → Prop := fun m => π.d m ≤ Θ D π m
  -- inside at all cuts ≤ m (and < n) gives both tests on a representative
  have tests : ∀ m < D.n, (∀ m' ≤ m, inside m') → ∀ σ p, R.exc σ ≤ π.e m → R.cls σ = π.paid m →
      p ≤ π.d m → p + h D m (R.exc σ) ≤ D.A ∧ (R.cls σ = true → p + f D m (R.exc σ) ≤ D.J m) := by
    intro m hm hin σ p hex hcl hp
    constructor
    · have hC : ∀ m' ≤ m, π.d m' ≤ D.C m' := by
        intro m' hm'; have := hin m' hm'; simp only [inside, Θ] at this
        split_ifs at this <;> linarith [hJC m']
      have := lookahead_h hu π m (by omega) hC
      have := h_mono hu m hex
      linarith
    · intro hpaid
      rw [hcl] at hpaid
      have hJ : ∀ m' ≤ m, π.d m' ≤ D.J m' := by
        intro m' hm'
        have hp' : π.paid m' = true := by
          -- class monotone downwards
          have key : ∀ s, s ≤ m - m' → π.paid (m - s) = true := by
            intro s
            induction s with
            | zero => intro _; simpa using hpaid
            | succ s ih =>
              intro hs
              have h1 := ih (by omega)
              have := π.paid_mono (m - (s + 1)) (by omega)
              rw [show m - (s + 1) + 1 = m - s by omega] at this
              exact this h1
          have := key (m - m') le_rfl
          rwa [show m - (m - m') = m' by omega] at this
        have := hin m' hm'; simp only [inside, Θ, hp'] at this; simpa using this
      have := lookahead_f hu hJg π m (by omega) hpaid hJ
      have := f_mono hu m hex
      linarith
  -- downward propagation of the invariant from a starting cut K
  have propagate : ∀ K ≤ D.n, Inv K → (∀ m, m ≤ K → m < D.n → inside m) → Inv 0 := by
    intro K hK hInvK hinK
    have : ∀ s ≤ K, Inv (K - s) := by
      intro s
      induction s with
      | zero => intro _; simpa using hInvK
      | succ s ih =>
        intro hs
        obtain ⟨σ, p, hT, hF, hex, hcl, hp⟩ := ih (by omega)
        set m := K - (s + 1) with hmdef
        have hm1 : m + 1 = K - s := by omega
        have hmn : m < D.n := by omega
        rw [← hm1] at hT hF hex hcl hp
        obtain ⟨σ', p', hG, hF', hex', hcl', hp'⟩ := H_step m hmn σ p hT hF hex hcl
        have hdm := π.d_step m hmn
        have hcost : p' ≤ π.d m := by
          have : D.u m * (R.exc σ' - D.b m) ≤ D.u m * (π.e m - D.b m) :=
            mul_le_mul_of_nonneg_left (by omega) (hu m)
          linarith
        have hin' : ∀ m' ≤ m, inside m' := fun m' hm' => hinK m' (by omega) (by omega)
        obtain ⟨t1, t2⟩ := tests m hmn hin' σ' p' hex' hcl' hcost
        obtain ⟨p'', hp'', hT''⟩ := H_keep m hmn σ' p' hG t1 t2
        exact ⟨σ', p'', hT'', hF', hex', hcl', le_trans hp'' hcost⟩
    simpa using this K le_rfl
  have final : Inv 0 → ∃ σ p, (σ, p) ∈ R.T 0 ∧ p ≤ π.d 0 := by
    rintro ⟨σ, p, hT, -, -, -, hp⟩; exact ⟨σ, p, hT, hp⟩
  -- case split on the history
  by_cases hall : ∀ m < D.n, inside m
  · -- never outside: start at the empty cut
    obtain ⟨σ, hT, hF, hex, hcl⟩ := H_start
    right; apply final
    exact propagate D.n le_rfl ⟨σ, 0, hT, hF, hex, hcl, by rw [π.d_start]⟩ (fun m _ hm => hall m hm)
  · push Not at hall
    by_cases h0 : inside 0
    · -- last return: k = largest index with inside on [0, k]
      let P : ℕ → Prop := fun k => ∀ m ≤ k, inside m
      have hP0 : P 0 := fun m hm => by rw [Nat.le_zero.mp hm]; exact h0
      obtain ⟨j, hjn, hjout⟩ := hall
      let k := Nat.findGreatest P j
      have hkP : P k := Nat.findGreatest_spec (Nat.zero_le j) hP0
      have hkj : k < j := by
        rcases Nat.lt_or_ge k j with h | h
        · exact h
        · exfalso; exact hjout (hkP j (by have := Nat.findGreatest_le (P := P) j; omega))
      have hkn : k < D.n := by omega
      have hk1 : ¬ inside (k + 1) := by
        intro hin1
        have : P (k + 1) := by
          intro m hm; rcases Nat.lt_or_ge m (k + 1) with h | h
          · exact hkP m (by omega)
          · rw [show m = k + 1 by omega]; exact hin1
        have := Nat.le_findGreatest (P := P) (show k + 1 ≤ j by omega) this
        omega
      have hout : Θ D π (k + 1) < π.d (k + 1) := lt_of_not_ge hk1
      obtain ⟨hprice, hrange⟩ := return_arith hu1 hJC hJg hg1 hCrise π hkn hout (hkP k le_rfl)
      obtain ⟨σ, hG, hF, hex, hcl⟩ := H_seed k hkn (π.e_nonneg k (by omega)) hrange
      obtain ⟨t1, t2⟩ := tests k hkn hkP σ _ hex hcl hprice
      obtain ⟨p', hp', hT⟩ := H_keep k hkn σ _ hG t1 t2
      right; apply final
      exact propagate k (by omega) ⟨σ, p', hT, hF, hex, hcl, le_trans hp' hprice⟩
        (fun m hm _ => hkP m hm)
    · -- outside at the end: d_0 ≥ Θ_0 + 1 ≥ J_0 + 1
      left
      have : Θ D π 0 < π.d 0 := lt_of_not_ge h0
      unfold Θ at this
      split_ifs at this <;> linarith [hJC 0]

/-- **Certificate corollary.** If the final table's prices are all `≥ 0` and `J_0 ≥ −1`, every real path has
`d_0 ≥ 0`. With `d_0 = F(P) − F(U)` (Stage 1 `price_identity`) this is `F(P) ≥ F(U)`. -/
theorem certificate
    (hu1 : ∀ i, 1 ≤ D.u i) (hJC : ∀ i, D.J i ≤ D.C i)
    (hJg : ∀ j, D.J j ≤ D.J (j + 1) + D.g j) (hg1 : ∀ j, D.g j ≤ 1)
    (hCrise : ∀ j, D.C j ≤ D.C (j + 1) + 1)
    (R : Relaxed D) (π : RealPath D) (Follows : ℕ → R.Key → Prop)
    (H_start : ∃ σ, (σ, (0 : ℤ)) ∈ R.T D.n ∧ Follows D.n σ ∧ R.exc σ ≤ π.e D.n ∧ R.cls σ = π.paid D.n)
    (H_seed : ∀ i < D.n, 0 ≤ π.e i →
      (π.e i < D.b i ∨ (π.e i = D.b i ∧ (D.C (i + 1) < D.C i ∨ D.g i = 1))) →
      ∃ σ, (σ, seedBase D (π.paid i) i + 1 + D.u i * (π.e i - D.b i)) ∈ R.Gen i ∧
        Follows i σ ∧ R.exc σ ≤ π.e i ∧ R.cls σ = π.paid i)
    (H_step : ∀ i < D.n, ∀ σ p, (σ, p) ∈ R.T (i + 1) → Follows (i + 1) σ → R.exc σ ≤ π.e (i + 1) →
      R.cls σ = π.paid (i + 1) →
      ∃ σ' p', (σ', p') ∈ R.Gen i ∧ Follows i σ' ∧ R.exc σ' ≤ π.e i ∧ R.cls σ' = π.paid i ∧
        p' ≤ p + D.u i * (R.exc σ' - D.b i))
    (H_keep : ∀ i < D.n, ∀ σ p, (σ, p) ∈ R.Gen i → p + h D i (R.exc σ) ≤ D.A →
      (R.cls σ = true → p + f D i (R.exc σ) ≤ D.J i) → ∃ p' ≤ p, (σ, p') ∈ R.T i)
    (hfinal : ∀ σ p, (σ, p) ∈ R.T 0 → 0 ≤ p) (hJ0 : -1 ≤ D.J 0) :
    0 ≤ π.d 0 := by
  rcases last_return hu1 hJC hJg hg1 hCrise R π Follows H_start H_seed H_step H_keep with h | ⟨σ, p, hT, hp⟩
  · linarith
  · linarith [hfinal σ p hT]

end Santa.LastReturn
