module
public import TSPred.PrefixEntropy
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

@[expose] public section
namespace TSPred.R17.PartitionLog

noncomputable def term (z : ℝ) (i : ℕ) : ℝ :=
  2 * (1 / (2 * (i : ℝ) + 1)) * z^(2*i+1)

/-- This is the actual tail bound in partition.py, including the first
    omitted denominator. It applies to the 20-term calculation and all n. -/
theorem enclosure (z : ℝ) (n : ℕ) (lo : 0 ≤ z) (hi : z ≤ 1/3) :
    let partialSum := ∑ i ∈ Finset.range n, term z i
    let value := Real.log ((1+z)/(1-z))
    partialSum ≤ value ∧ value ≤ partialSum + 2*z^(2*n+1)/((2*(n:ℝ)+1)*(1-z^2)) := by
  have h : |z| < 1 := by rw [abs_of_nonneg lo]; linarith
  have total : HasSum (term z) (Real.log ((1+z)/(1-z))) := by
    rw [Real.log_div (by linarith) (by linarith)]
    exact Real.hasSum_log_sub_log_of_abs_lt_one h
  have tail := (hasSum_nat_add_iff' n).mpr total
  have lower : 0 ≤ Real.log ((1+z)/(1-z)) - ∑ i ∈ Finset.range n, term z i :=
    hasSum_le (fun i => by unfold term; positivity) (hasSum_zero (α := ℝ)) tail
  have hz : z^2 < 1 := by nlinarith
  have geo := (hasSum_geometric_of_lt_one (sq_nonneg z) hz).mul_left (term z n)
  have major (i : ℕ) : term z (i+n) ≤ term z n * (z^2)^i := by
    have coeff : 1 / (2*((i+n:ℕ):ℝ)+1) ≤ 1 / (2*(n:ℝ)+1) := by
      apply one_div_le_one_div_of_le (by positivity)
      push_cast
      linarith [Nat.cast_nonneg (α:=ℝ) i]
    unfold term
    rw [show 2*(i+n)+1 = 2*n+1+2*i by omega,pow_add,pow_mul]
    rw [← mul_assoc]
    gcongr
  have upper := hasSum_le major tail geo
  have rewriteTail :
      term z n * (1-z^2)⁻¹ = 2*z^(2*n+1)/((2*(n:ℝ)+1)*(1-z^2)) := by
    unfold term
    simp only [div_eq_mul_inv,mul_inv]
    ring
  rw [rewriteTail] at upper
  dsimp only
  constructor <;> linarith

theorem normalized (x : ℝ) (k : ℕ) (lower : 2^k ≤ x) (upper : x ≤ 2^(k+1)) :
    let z := (x-2^k)/(x+2^k)
    0 ≤ z ∧ z ≤ 1/3 ∧ Real.log x = k * Real.log 2 + Real.log ((1+z)/(1-z)) := by
  have b : (0:ℝ) < 2^k := by positivity
  have xPos : 0 < x := b.trans_le lower
  have den : 0 < x+2^k := by positivity
  rw [pow_succ] at upper
  dsimp only
  refine ⟨div_nonneg (by linarith) den.le, (div_le_iff₀ den).mpr (by linarith), ?_⟩
  have ratio : (1+(x-2^k)/(x+2^k))/(1-(x-2^k)/(x+2^k)) = x/2^k := by
    have nonzero : 1-(x-2^k)/(x+2^k) ≠ 0 := by
      have lt : (x-2^k)/(x+2^k) < 1 := (div_lt_one den).mpr (by linarith)
      linarith
    field_simp
    ring
  rw [ratio,Real.log_div xPos.ne' b.ne',Real.log_pow]
  ring

theorem count_length (z o : ℝ) (zero : 0 < z) (one : 0 < o) :
    (z+o) * Real.binEntropy (o/(z+o)) =
      (z+o)*Real.log (z+o) - z*Real.log z - o*Real.log o := by
  have n : 0 < z+o := by positivity
  rw [Real.binEntropy_eq_negMulLog_add_negMulLog_one_sub]
  rw [show 1-o/(z+o)=z/(z+o) by field_simp; ring]
  simp only [Real.negMulLog_def]
  rw [Real.log_div one.ne' n.ne',Real.log_div zero.ne' n.ne']
  field_simp
  ring

end TSPred.R17.PartitionLog
