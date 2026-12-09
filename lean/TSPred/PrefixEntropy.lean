module
public import Mathlib.Analysis.SpecialFunctions.BinaryEntropy
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

@[expose] public section
namespace TSPred.R17
open Set

private noncomputable def minority (p : ℝ) := min p (1-p)

private theorem minority_mem {p : ℝ} (hp : p ∈ Icc (0:ℝ) 1) :
    minority p ∈ Icc (0:ℝ) 2⁻¹ := by
  unfold minority
  constructor
  · exact le_min hp.1 (sub_nonneg.mpr hp.2)
  · rcases le_total p (1-p) with h | h
    · rw [min_eq_left h]; linarith
    · rw [min_eq_right h]; linarith

private theorem fold_entropy (p : ℝ) : Real.binEntropy (minority p) = Real.binEntropy p := by
  unfold minority
  rcases le_total p (1-p) with h | h
  · rw [min_eq_left h]
  · rw [min_eq_right h,Real.binEntropy_one_sub]

private theorem fold_product (p : ℝ) : minority p * (1-minority p) = p*(1-p) := by
  unfold minority
  rcases le_total p (1-p) with h | h
  · rw [min_eq_left h]
  · rw [min_eq_right h]; ring

theorem entropy_order {x y : ℝ} (hx : x ∈ Icc (0:ℝ) 1) (hy : y ∈ Icc (0:ℝ) 1) :
    Real.binEntropy x < Real.binEntropy y ↔ x*(1-x) < y*(1-y) := by
  have increasing : StrictMonoOn (fun p : ℝ => p*(1-p)) (Icc (0:ℝ) 2⁻¹) := by
    intro u _ v hv huv
    have positive : 0 < 1-u-v := by linarith [hv.2]
    change u*(1-u) < v*(1-v)
    nlinarith [mul_pos (sub_pos.mpr huv) positive]
  have left := minority_mem hx
  have right := minority_mem hy
  calc
    _ ↔ Real.binEntropy (minority x) < Real.binEntropy (minority y) := by rw [fold_entropy,fold_entropy]
    _ ↔ minority x < minority y := Real.binEntropy_strictMonoOn.lt_iff_lt left right
    _ ↔ minority x*(1-minority x) < minority y*(1-minority y) :=
      (increasing.lt_iff_lt left right).symm
    _ ↔ _ := by rw [fold_product,fold_product]

/-- Ideal binary length of n events under a single empirical probability. -/
noncomputable def staticBits (n ones : ℝ) := n * Real.binEntropy (ones/n) / Real.log 2

/-- a,b are the counts of zeros and ones outside the flip set. c,d are
    the corresponding counts on that set. The statement includes ties and
    cases with one empty class; only the total population must be positive. -/
theorem static_improves (a b c d : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d)
    (positive : 0 < a+b+c+d) :
    staticBits (a+b+c+d) (b+c) < staticBits (a+b+c+d) (b+d) ↔ 0 < (a-b)*(d-c) := by
  let n := a+b+c+d
  have hn : 0 < n := positive
  have after : (b+c)/n ∈ Icc (0:ℝ) 1 := by
    exact ⟨div_nonneg (add_nonneg hb hc) hn.le,(div_le_one hn).mpr (by unfold n; linarith)⟩
  have before : (b+d)/n ∈ Icc (0:ℝ) 1 := by
    exact ⟨div_nonneg (add_nonneg hb hd) hn.le,(div_le_one hn).mpr (by unfold n; linarith)⟩
  have product (x : ℝ) : x/n*(1-x/n) = (x*(n-x))/(n*n) := by
    field_simp
  unfold staticBits
  rw [div_lt_div_iff_of_pos_right (Real.log_pos (by norm_num : (1:ℝ)<2)),
      mul_lt_mul_iff_right₀ positive,entropy_order after before,product,product,
      div_lt_div_iff_of_pos_right (mul_pos hn hn),← sub_pos]
  unfold n
  ring_nf

/-- Signed parent minus coded cost on the flipped subset with a frozen pair of Q15 prices. -/
theorem frozen_delta (c d p₀ p₁ : ℤ) :
    (c*p₀+d*p₁) - (d*p₀+c*p₁) = (d-c)*(p₁-p₀) := by ring

end TSPred.R17
