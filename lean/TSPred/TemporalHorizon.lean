module
public import TSPred.JointSyntax
@[expose] public section
namespace TSPred.TemporalHorizon

/-- Cross-multiplied rate envelope. No distribution or IID assumption is
    implicit in a convex-hull forecast for an unobserved GOP. -/
theorem aggregate (lo hi w d r D R : Rat) (wok : 0≤w)
    (current : lo*R≤D ∧ D≤hi*R) (next : lo*r≤d ∧ d≤hi*r) :
    lo*(R+w*r)≤D+w*d ∧ D+w*d≤hi*(R+w*r) := by
  have h₁:=Rat.mul_nonneg wok (by grind : 0≤d-lo*r)
  have h₂:=Rat.mul_nonneg wok (by grind : 0≤hi*r-d)
  grind

end TSPred.TemporalHorizon
