module

public import TSPred.Remap
public import Mathlib.Algebra.BigOperators.Group.Finset.Basic

@[expose] public section

namespace TSPred

/-- 给定幅值直方图及固定码长表时，所有样本经重映射后的总成本。
    若表中使用定点比特，结果沿用相同单位。 -/
def histogramCost (support : Finset Nat) (count bitCost : Nat → Nat) (p : Nat) : Nat :=
  ∑ a ∈ support, count a * bitCost (encodeLevel p a)

theorem encodeLevel_zero_predictor (a : Nat) : encodeLevel 0 a = a := by
  unfold encodeLevel
  grind

/-- p = 0 时，直方图成本等于直接按原始幅值查表的成本。 -/
theorem histogramCost_zero_predictor (support : Finset Nat) (count bitCost : Nat → Nat) :
    histogramCost support count bitCost 0 = ∑ a ∈ support, count a * bitCost a := by
  simp only [histogramCost, encodeLevel_zero_predictor]

end TSPred
