module
public import ATG8.Witness
/-! E1: the two environments with a ternary probability menu.
The actual log-score constants use only log₂ 3 ∈ (1,2).
-/
@[expose] public section
namespace ATG8
open Finset
noncomputable section

inductive Decision where
  | fair | predict (b : Bool)
deriving DecidableEq
open Decision

/-- Normalized odds score when the favored direction would pay s.
For the opposite direction use (log₂ 3 - 2)-s. -/
def payment (c s : ℝ) (truth : Bool) : Decision → ℝ
  | fair => 0
  | predict b => if b=truth then s else -2*c-s

theorem payment_top {c s : ℝ} (hc : 0 < c) (hs : 0 ≤ s)
    (b : Bool) (a : Decision) : payment c s b a ≤ s := by
  cases a with
  | fair => exact hs
  | predict t => simp only [payment]; split <;> linarith

theorem payment_wrong {c s : ℝ} (hc : 0 < c) (hs : 0 ≤ s)
    (b : Bool) (a : Decision) (h : a ≠ predict b) : payment c s b a ≤ 0 := by
  cases a with
  | fair => exact le_rfl
  | predict t =>
    have hne : t ≠ b := fun e => h (congrArg predict e)
    simp [payment,hne];linarith

def starWeight (n : ℕ) (s c : ℝ) := ((n:ℝ)-1/2)*s/c

theorem star_fee (n : ℕ) (s c : ℝ) (hc : 0 < c) :
    starWeight n s c * c = ((n:ℝ)-1/2)*s := div_mul_cancel₀ _ hc.ne'

theorem must_get_every_sign {U : Type*} [Fintype U] {c s : ℝ}
    (hc : 0 < c) (hs : 0 < s) (truth : U → Bool) (a : U → Decision)
    (good : starWeight (Fintype.card U) s c * c <
       ∑ i, payment c s (truth i) (a i)) :
    ∀ i, a i = predict (truth i) := by
  classical
  intro i
  by_contra h
  have bnd : ∑ j, payment c s (truth j) (a j) ≤
      ∑ j, (s - if j=i then s else 0) := by
    refine sum_le_sum fun j _ => ?_
    by_cases e : j=i
    · subst j
      simpa using payment_wrong hc hs.le (truth i) (a i) h
    · simpa [e] using payment_top hc hs.le (truth j) (a j)
  rw [star_fee _ _ _ hc] at good
  simp [sum_sub_distrib] at bnd
  linarith

theorem two_domain_bound {L : Type*} [Fintype L] (m : ℕ)
    (tag : (Fin m → Bool) → L) (row : L → Fin m → Decision)
    (star : Decision) {c s : ℝ} (hc : 0 < c) (hs : 0 < s)
    (first : 0 < starWeight (Fintype.card ((Fin m → Bool) × Fin m)) s c *
      payment c s true star +
      ∑ i : (Fin m → Bool) × Fin m, payment c 0 (i.1 i.2) (row (tag i.1) i.2))
    (second : 0 < starWeight (Fintype.card ((Fin m → Bool) × Fin m)) s c *
      (if star = fair then 0 else -c) +
      ∑ i : (Fin m → Bool) × Fin m, payment c s (i.1 i.2) (row (tag i.1) i.2)) :
    2^m ≤ Fintype.card L := by
  have neg : ∑ i : (Fin m → Bool) × Fin m, payment c 0 (i.1 i.2) (row (tag i.1) i.2) ≤ 0 :=
    sum_nonpos (fun _ _ => payment_top hc le_rfl _ _)
  have hstar : star ≠ fair := by
    intro e
    rw [e] at first
    rw [show payment c s true fair = 0 from rfl,mul_zero,zero_add] at first
    exact (not_lt_of_ge neg) first
  rw [ite_eq_right hstar,mul_neg] at second
  have all := must_get_every_sign (U := (Fin m → Bool) × Fin m) hc hs
    (fun i => i.1 i.2) (fun i => row (tag i.1) i.2) (by linarith)
  have hinj : Function.Injective tag := by
    intro u v e
    funext j
    have h := all (u,j)
    have k := all (v,j)
    dsimp at h k
    rw [e] at h
    exact Decision.predict.inj (h.symm.trans k)
  simpa [Fintype.card_fun] using Fintype.card_le_of_injective tag hinj

theorem all_signs_margin {U : Type*} [Fintype U] (s c : ℝ) (hc : 0 < c)
    (truth : U → Bool) :
    (∑ i, payment c s (truth i) (predict (truth i))) -
        starWeight (Fintype.card U) s c*c = s/2 := by
  rw [star_fee _ _ _ hc]
  simp [payment]
  ring

end
end ATG8
