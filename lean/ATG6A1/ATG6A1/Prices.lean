module
public import Mathlib.Analysis.SpecialFunctions.Log.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Positivity
/-! Rate certificates. No entropy or coding assumptions inside these algebraic lemmas. -/
public section
namespace ATG6A1
open Finset
noncomputable section

/-- A feasible memory assignment can never recover more than the
cut prices plus the weights of entirely uncut relations. -/
theorem cut_bound {I T : Type*} [Fintype I] (D : Finset T)
    (uses : I → T → ℝ) (x w : I → ℝ) (m : T → ℝ)
    (hx : ∀ i, 0 ≤ x i) (hw : ∀ i, x i ≤ w i)
    (hm : ∀ t ∈ D, ∑ i, uses i t*x i ≤ m t)
    (he : ∀ i, (∑ t ∈ D, uses i t) = 0 ∨ 1 ≤ ∑ t ∈ D, uses i t) :
    ∑ i, x i ≤ (∑ t ∈ D, m t) +
      ∑ i, if (∑ t ∈ D, uses i t) = 0 then w i else 0 := by
  apply le_trans _ (add_le_add_left (sum_le_sum hm) _)
  rw [sum_comm, ← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  rw [← sum_mul]
  rcases he i with h|h
  · simp [h,hw i]
  · simp only [ite_eq_right (show ¬(∑ t ∈ D, uses i t)=0 by linarith),add_zero]
    exact le_mul_of_one_le_left (hx i) h

/-- If each positive contribution needs a whole register on every
crossed cut, replacing the contributions by their support is feasible. -/
theorem positive_support {I T : Type*} [Fintype I] (crossing : T → Finset I)
    (m : T → ℝ) (g c : I → ℝ) (charge : T → I → ℝ)
    (hcost : ∀ i, g i ≤ c i)
    (hc : ∀ t, ∑ i ∈ crossing t, charge t i ≤ m t)
    (hn : ∀ t i, 0 ≤ charge t i)
    (hi : ∀ t i, i ∈ crossing t → 0 < g i → 1 ≤ charge t i) :
    (∀ t, ∑ i ∈ crossing t, (if 0 < g i then (1:ℝ) else 0) ≤ m t) ∧
    ∑ i, g i ≤ ∑ i, (if 0 < g i then c i else 0) := by
  constructor
  · intro t
    refine le_trans (sum_le_sum fun i h => ?_) (hc t)
    split
    · exact hi t i h ‹_›
    · exact hn t i
  · refine sum_le_sum fun i _ => ?_
    split
    · exact hcost i
    · exact le_of_not_gt ‹_›

/-- D1, turning a descending slope chain into nonnegative weights.
R and D are rank and defect along the chain intersected with a test space. -/
theorem chain_price (a R D : ℕ → ℝ) (n : ℕ) (h0 : R 0 = 0) (g0 : D 0 = 0)
    (h : ∀ i < n, D (i+1) - D i ≤ a i * (R (i+1) - R i)) :
    D n ≤ (∑ i ∈ range n, (a i - a (i+1))*R (i+1)) + a n * R n := by
  induction n with
  | zero => simp [h0,g0]
  | succ n ih =>
    rw [sum_range_succ]
    have prev := ih (fun i hi => h i (by omega))
    linarith [h n (by omega)]

theorem chain_total (a : ℕ → ℝ) (n : ℕ) :
    (1-a 0)+(∑ i ∈ range n, (a i - a (i+1)))+a n = 1 := by
  induction n with
  | zero => simp
  | succ n ih => rw [sum_range_succ]; linarith

/-- Single-step supermodular inequality used before applying chain_price. -/
theorem defect_step (dx dy du dv x y u v slope : ℝ)
    (sup : dx + dv ≤ dy + du)
    (growth : du-dv ≤ slope*(u-v)) (rank : u-v=x-y) :
    dx-dy ≤ slope*(x-y) := by
  rw [rank] at growth
  linarith

/-- A direct verification of the support envelope for independent
cut prices. The terminal bound is the loss of using a selected set
of whole intervals as a proxy for any fractional solution. -/
theorem price_factor {I : Type*} [Fintype I]
    (g c x : I → ℝ) (K opt : ℝ) (hk : 0 ≤ K)
    (h : ∀ i, g i ≤ K*(c i * x i)) (hopt : ∑ i, c i * x i ≤ opt) :
    ∑ i, g i ≤ K*opt := by
  apply le_trans _ (mul_le_mul_of_nonneg_left hopt hk)
  rw [mul_sum]
  exact sum_le_sum (fun i _ => h i)

set_option exponentiation.threshold 600 in
/-- F6, use a sixtieth power of the reduced integer comparison. -/
theorem hamming_strict :
    (3^24:ℕ)^180 * 2^ (128*240) < (9^9*23^23)^240 * 2^(32*180) := by
  have h : (3^24:ℕ)^3 * 2^512 < (9^9*23^23)^4 * 2^96 := by norm_num
  have t := Nat.pow_lt_pow_left h (show 60 ≠ 0 by decide)
  rw [mul_pow, mul_pow, ← pow_mul ((3:ℕ)^24), ← pow_mul ((9:ℕ)^9*23^23), ← pow_mul (2:ℕ), ← pow_mul (2:ℕ)] at t
  rw [show 3*60 = (180:ℕ) by decide, show 4*60 = (240:ℕ) by decide,
      show 512*60 = (128*240:ℕ) by decide, show 96*60 = (32*180:ℕ) by decide] at t
  exact t
end
end ATG6A1
