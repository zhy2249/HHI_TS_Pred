module
public import TSPred.BinaryMagnitude
import Mathlib.Tactic.Linarith

@[expose] public section
namespace TSPred.R17.SliceSavings

/-- Immediate price of the actual selected error label at the parent model. -/
theorem direct (g e : Bool) (p : Nat × Nat) :
    (cost p g : Int) - cost p e =
      ((g.toNat : Int) - e.toNat) * ((p.2 : Int) - p.1) := by
  cases g <;> cases e <;> simp [cost]

/-- Label, history, and context routing are evaluated in that order. The
    final two terms compare the same semantic bit under different states. -/
theorem decomposition (g e : Bool) (p : Nat × Nat) (adaptive rerouted : Int) :
    (cost p g : Int) - rerouted =
      ((g.toNat : Int) - e.toNat) * ((p.2 : Int) - p.1) +
      ((cost p e : Int) - adaptive) + (adaptive-rerouted) := by
  rw [← direct g e p]
  omega

structure Population where
  events : Nat
  saving : Int
  repeats : Nat

/-- The integer form of a lower bound on a mixture of the measured strata.
    This does not extrapolate that bound to new coefficient populations. -/
theorem mixture (xs : List Population) (numerator denominator : Int)
    (bounds : ∀ x ∈ xs, numerator*x.events ≤ denominator*x.saving) :
    numerator * (xs.map (fun x => (x.repeats:Int) * x.events)).sum ≤
    denominator * (xs.map (fun x => (x.repeats:Int) * x.saving)).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have here := mul_le_mul_of_nonneg_left (bounds x (by simp)) (Int.natCast_nonneg x.repeats)
    have later := ih (fun y hy => bounds y (by simp [hy]))
    simp only [List.map_cons,List.sum_cons]
    linarith

end TSPred.R17.SliceSavings
