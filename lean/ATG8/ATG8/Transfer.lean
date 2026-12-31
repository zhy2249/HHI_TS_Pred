module
public import ATG8.Witness
/-! Finite pieces of the multi-environment dual, robust merging and
rounding. These lemmas do not postulate a parametric probability model. -/
public section
namespace ATG8
open Finset
noncomputable section

/-- A strictly improving direction cannot have a neutralizing mixture. -/
theorem no_neutral {I E : Type*} [Fintype I] [Fintype E] [Nonempty E]
    (a : I → ℝ) (v : I → E → ℝ) (p : E → ℝ) (hp : ∀ e, 0 ≤ p e)
    (hs : ∑ e, p e = 1) (h : ∀ e, 0 < score a v e) :
    ¬ (∀ i, ∑ e, p e * v i e = 0) := by
  classical
  intro neutral
  obtain ⟨e,he⟩ : ∃ e, 0 < p e := by
    by_contra! hu
    have q := sum_nonpos (s := (univ : Finset E)) (fun j _ => hu j)
    linarith
  have gt : 0 < ∑ d, p d * score a v d :=
    sum_pos' (fun j _ => mul_nonneg (hp j) (h j).le) ⟨e,mem_univ _,mul_pos he (h e)⟩
  have eq : (∑ d, p d * score a v d) = 0 := by
    unfold score
    simp_rw [mul_sum]
    rw [sum_comm]
    apply sum_eq_zero
    intro i _
    calc
      _ = a i * ∑ d, p d * v i d := by
        rw [mul_sum];exact sum_congr rfl fun d _ => by ring
      _ = 0 := by rw [neutral i,mul_zero]
  exact gt.ne' eq

/-- C3. The comparison must be made on the whole least-favourable
face. Attainment of the two minima is enough for both implications. -/
theorem strict_addition {T : Type*} (old inc : T → ℝ) (s t : T)
    (h : ∀ i, 0 ≤ inc i) (ho : ∀ i, old s ≤ old i)
    (hn : ∀ i, old t + inc t ≤ old i + inc i) :
    old s < old t + inc t ↔ ∀ i, old i = old s → 0 < inc i := by
  constructor
  · intro g i hi
    linarith [hn i]
  · intro k
    by_cases e : old t = old s
    · linarith [k t e]
    · have lt := lt_of_le_of_ne (ho t) (Ne.symm e)
      linarith [h t]

/-- F1. Exact tolerated loss for a fixed causal partition. -/
theorem merge_tolerance {T : Type*} (full price : T → ℝ) (s t : T)
    (h : ∀ i, full t-price t ≤ full i-price i) (eps : ℝ) :
    full s - (full t-price t) ≤ eps ↔
    ∀ i, price i ≤ full i-full s+eps := by
  constructor
  · intro e i; linarith [h i]
  · intro e;linarith [e t]

theorem quadratic_witness (a h g : ℝ) (hp : 0 < h) (ha : 0 < a)
    (bound : 4*a/h*a - h*(4*a/h)^2/8 ≤ g) :
    0 < g ∧ 2*a^2/h ≤ g := by
  have e : 4*a/h*a - h*(4*a/h)^2/8 = 2*a^2/h := by field_simp; ring
  rw [e] at bound
  exact ⟨lt_of_lt_of_le (by positivity) bound,bound⟩

theorem discrete_margin {I : Type*} [Fintype I] (u e r w : I → ℝ)
    (t g : ℝ) (ht : 0 ≤ t) (dir : g ≤ ∑ i, r i*u i)
    (gap : ∑ i, (|r i| * |e i|+w i*(t*u i+e i)^2/8) < t*g) :
    0 < ∑ i, (r i*(t*u i+e i)-w i*(t*u i+e i)^2/8) := by
  have b := lt_of_lt_of_le gap (mul_le_mul_of_nonneg_left dir ht)
  rw [mul_sum] at b
  have l := sub_pos.mpr b
  rw [← sum_sub_distrib] at l
  refine lt_of_lt_of_le l (sum_le_sum fun i _ => ?_)
  have t0 := neg_le_abs (r i * e i)
  rw [abs_mul] at t0
  linarith

theorem rounded_bytes (x y : ℕ) :
    (8*((x+9 : ℕ)/8) : ℤ) - 8*((y+9 : ℕ)/8) =
      (x:ℤ)-y+((8*((x+9 : ℕ)/8):ℤ)-x-2)-((8*((y+9 : ℕ)/8):ℤ)-y-2) := by
  omega
end
end ATG8
