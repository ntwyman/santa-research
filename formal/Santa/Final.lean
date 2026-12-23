/-
End-to-end theorem (A1g): optimality of an incumbent `U` for a canonical instance, from
(i) the table semantics of the search (`ExpandSem`, `SeedSem`, start key, tests/minimisation `hK`),
(ii) facts about the ceiling data `D`, and
(iii) the reported final values (`hfinal`, `hJ0`).
The reservation conversion and the exchange/dominance arguments are no longer hypotheses: they are proved
(`planPath`, `planPath_exc`, `code_sim`, `step_obligation`, `seed_obligation`).
-/
import Santa.Convert
import Santa.Main

namespace Santa
open LastReturn

theorem optimality_canonical (I : Inst) (hW : I.W = 100) (hcan : Canon I) (hn : 0 < I.n) (U : Plan I)
    (D : Data) (hDn : D.n = I.n) (hDu : ∀ t, D.u t = (u I t : ℤ)) (hDb : ∀ t, D.b t = exc U t)
    (hDr : ∀ j, D.r j = riseZ I j) (hDz : ∀ j, D.zs j = decide (slackZ I j = 0))
    (hJC : ∀ i, D.J i ≤ D.C i) (hJg : ∀ j, D.J j ≤ D.J (j + 1) + D.g j) (hg1 : ∀ j, D.g j ≤ 1)
    (hCrise : ∀ j, D.C j ≤ D.C (j + 1) + 1)
    {mergeOpen : Multiset ℕ → Multiset ℕ} (hM : MergeOK mergeOpen) (Gen T : ℕ → Set (SState × ℤ))
    (hE : ExpandSem D mergeOpen I.c Gen T) (hS : SeedSem D (slackZ I) Gen)
    (h0 : ((⟨0, 0, 0, 0⟩ : SState), (0 : ℤ)) ∈ T I.n)
    (hK : ∀ i < D.n, ∀ σ p, (σ, p) ∈ Gen i → p + h D i σ.e ≤ D.A →
      (clsOf σ = true → p + f D i σ.e ≤ D.J i) → ∃ p' ≤ p, (σ, p') ∈ T i)
    (hfinal : ∀ σ p, (σ, p) ∈ T 0 → 0 ≤ p) (hJ0 : -1 ≤ D.J 0) :
    ∀ P : Plan I, cost U ≤ cost P := by
  intro P
  have hu1 : ∀ i, 1 ≤ D.u i := by
    intro i; rw [hDu]; unfold u; split_ifs <;> push_cast <;> omega
  have V := vol_canonical (I := I) hW hcan
  let π := planPath P hW hcan
  have hπ := certificate_concrete D hDn hDr hDz V π hu1 hJC hJg hg1 hCrise hM Gen T hE hS
    (hDn ▸ h0) hK hfinal hJ0
  exact optimality_of_path U P hn D hDn hDu hDb (π.toReal D hDn hDr hDz V)
    (fun t _ => planPath_exc P hW hcan t) hπ

end Santa
