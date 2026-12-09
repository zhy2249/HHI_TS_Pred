module
public import TSPred.PricePolarity
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.SplitIfs

@[expose] public section
namespace TSPred.R17.AmplitudePrior
open Finset PricePolarity

/-- Finite weights on positive magnitudes 1 through limit, conditional on
    the information preceding this decision. Neither zeros nor bypass enter. -/
def mass (f : Nat → Nat) (limit : Nat) := ∑ i ∈ range limit, f (i+1)

def hits (f : Nat → Nat) (limit h : Nat) :=
  ∑ i ∈ range limit, if gt (encodeLevel h (i+1)) then 0 else f (i+1)

theorem hit_mass (f : Nat → Nat) (limit h : Nat) (nonempty : 0 < limit) (fits : h ≤ limit) :
    hits f limit h = f (max 1 h) := by
  let index := max 1 h - 1
  have valid : index ∈ range limit := mem_range.mpr (by unfold index; omega)
  have key : index+1 = max 1 h := by unfold index; omega
  unfold hits
  rw [sum_eq_single_of_mem index valid]
  · rw [flag_identity _ _ (by omega),key]
    simp
  · intro j _ other
    rw [flag_identity _ _ (by omega)]
    have diff : j+1 ≠ max 1 h := by omega
    simp [diff]

/-- A decreasing mass function gives h p(h) ≤ 1 after normalization.
    In fact it suffices that none of 1,...,h have less mass than h. -/
theorem mass_bound (f : Nat → Nat) (limit h : Nat) (fits : h ≤ limit)
    (order : ∀ i, 1 ≤ i → i ≤ h → f h ≤ f i) :
    h * f h ≤ mass f limit := by
  calc
    _ = ∑ _i ∈ range h, f h := by simp
    _ ≤ ∑ i ∈ range h, f (i+1) := by
      apply sum_le_sum
      intro i hi
      exact order _ (by omega) (mem_range.mp hi)
    _ ≤ _ := by
      unfold mass
      exact sum_le_sum_of_subset_of_nonneg (range_mono fits) (fun _ _ _ => Nat.zero_le _)

/-- Derive the relevant majority from the original magnitude weights, then
    compare both legal binary labelings at the actual pre-bin price pair. -/
theorem expected_minimum (f : Nat → Nat) (limit h : Nat) (p : Nat × Nat) (d : Bound)
    (nonempty : 0 < limit) (fits : h ≤ limit) (known : d ≠ .unknown) (sound : Holds d h)
    (low : h ≤ 1 → mass f limit ≤ 2*f 1)
    (high : 1 < h → ∀ i, 1 ≤ i → i ≤ h → f h ≤ f i) (other : Bool) :
    let hitMass := hits f limit h
    let missMass := mass f limit - hitMass
    loss hitMass missMass p (swap d p) ≤ loss hitMass missMass p other := by
  rw [hit_mass f limit h nonempty fits]
  cases d with
  | unknown => contradiction
  | small =>
    change h ≤ 1 at sound
    rw [Nat.max_eq_left sound]
    exact small_optimal _ _ _ (by have := low sound; omega) _
  | large =>
    change 1 < h at sound
    rw [Nat.max_eq_right (by omega : 1 ≤ h)]
    have bound := mass_bound f limit h fits (high sound)
    have two : 2 * f h ≤ h * f h := Nat.mul_le_mul_right _ sound
    exact large_optimal _ _ _ (by omega) _

end TSPred.R17.AmplitudePrior
