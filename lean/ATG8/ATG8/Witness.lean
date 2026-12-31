module
public import Mathlib.Analysis.SpecialFunctions.Log.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Positivity
public import Mathlib.Tactic.FieldSimp
/-! D2: constructive reduction to D cells over real scores.
 No rank assumption on the design. -/
@[expose] public section
namespace ATG8
open Finset
noncomputable section

variable {I E : Type*} [Fintype I]

def score (a : I → ℝ) (v : I → E → ℝ) (e : E) := ∑ i, a i * v i e

theorem pivot_score (a : I → ℝ) (v : I → E → ℝ) (p : I) (d e : E) :
    score a (fun i z => v i z - v i d / v p d * v p z) e =
    score a v e - score a v d / v p d * v p e := by
  unfold score
  simp only [mul_sub, sum_sub_distrib, div_eq_mul_inv, sum_mul]
  congr 1
  exact sum_congr rfl fun i _ => by ring

/-- Preserve every component of a signed gain vector using at most
as many atoms as there are environments. -/
theorem sparse_score (D : Finset E) (a : I → ℝ) (v : I → E → ℝ) :
    ∃ (P : Finset I) (b : I → ℝ), P.card ≤ D.card ∧
      (∀ i, i ∉ P → b i = 0) ∧ ∀ e ∈ D, score b v e = score a v e := by
  classical
  induction D using Finset.induction_on generalizing v with
  | empty => exact ⟨∅,fun _ => 0,by simp,by simp,by simp⟩
  | @insert d D hd ih =>
    by_cases nz : ∃ p, v p d ≠ 0
    · obtain ⟨p,hp⟩ := nz
      let M := fun i e => v i e - v i d / v p d * v p e
      obtain ⟨P,b,hsize,hzero,he⟩ := ih M
      let delta := (score a v d - score b v d) / v p d
      let c := fun i => b i + (if i=p then delta else 0)
      have eq (e : E) : score c v e = score b v e + delta * v p e := by
        unfold score c
        simp [add_mul,sum_add_distrib,ite_mul]
      refine ⟨insert p P,c,?_,?_,?_⟩
      · rw [card_insert_of_notMem hd]
        exact (card_insert_le p P).trans (Nat.succ_le_succ hsize)
      · intro i hi
        simp at hi
        simp [c,hzero i hi.2,hi.1]
      · intro e hei
        rw [eq]
        rcases mem_insert.mp hei with h|h
        · subst e
          unfold delta
          rw [div_mul_cancel₀ _ hp]
          ring
        · have h1 := he e h
          unfold M at h1
          rw [pivot_score,pivot_score] at h1
          unfold delta
          rw [sub_div,sub_mul]
          linarith
    · push Not at nz
      obtain ⟨P,b,hsize,hzero,he⟩ := ih v
      refine ⟨P,b,hsize.trans (card_le_card (subset_insert _ _)),hzero,?_⟩
      intro e hei
      rcases mem_insert.mp hei with h|h
      · subst e; simp [score,nz]
      · exact he e h

theorem positive_atoms [Fintype E] (a : I → ℝ) (v : I → E → ℝ)
    (h : ∀ e, 0 < score a v e) :
    ∃ b : I → ℝ, #{i | b i ≠ 0} ≤ Fintype.card E ∧ ∀ e, 0 < score b v e := by
  classical
  obtain ⟨P,b,sz,z,he⟩ := sparse_score univ a v
  refine ⟨b,?_,?_⟩
  · rw [← card_univ]
    refine (card_le_card ?_).trans sz
    intro i hi
    by_contra no
    exact (mem_filter.mp hi).2 (z i no)
  · intro e;rw [he e (mem_univ _)];exact h e

theorem chain_margin (a : ℕ → ℝ) (eps : ℝ) (n : ℕ)
    (rise : ∀ i < n, eps ≤ a (i+1) - a i) :
    (n:ℝ)*eps ≤ a n - a 0 := by
  induction n with
  | zero => simp
  | succ n ih =>
    have g := ih (fun i hi => rise i (by omega))
    rw [Nat.cast_succ,add_mul,one_mul]
    linarith [rise n (by omega)]

theorem chain_labels {L : Type*} [Fintype L] (D : ℕ)
    (c : Fin (D+1) → L) (action : L → ℝ)
    (rise : ∀ i : Fin D, action (c i.castSucc) < action (c i.succ)) :
    D+1 ≤ Fintype.card L := by
  have h : StrictMono (fun i => action (c i)) := Fin.strictMono_iff_lt_succ.mpr rise
  have e : Function.Injective c := fun _ _ eq => h.injective (congrArg action eq)
  simpa using Fintype.card_le_of_injective c e

end
end ATG8
