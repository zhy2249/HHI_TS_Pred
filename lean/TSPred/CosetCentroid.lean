module
public import TSPred.QuantCentroid
public import TSPred.DependentSupport
@[expose] public section
namespace TSPred.CosetCentroid
open TSPred.QuantCentroid

def index (m parity : Nat) := 2*m-parity

theorem first_odd {m e : Nat} (_nonzero : 0<m) (valid : e≤1) :
    index m e=1 ↔ m=1 ∧ e=1 := by unfold index;omega

theorem first_even {m e : Nat} (_nonzero : 0<m) (valid : e≤1) :
    index m e=2 ↔ m=1 ∧ e=0 := by unfold index;omega

/-- Even the nominal zero-rate cells have different centre shifts: the zero
    neighbour is shared by both cosets. Actual native corrections and rate
    shifts therefore require separate measurements. -/
theorem midpoint_shift (e step : Rat) :
    (2*((2-e)*step)+(4-e)*step)-4*((2-e)*step) = e*step := by grind

def kFor (mode parity : Nat) (k : Int) :=
  if mode=0 then (if parity=0 then k else 0)
  else if mode=1 then (if parity=1 then k else 0)
  else if parity=1 then k else -k

theorem even_only (k : Int) : kFor 0 0 k=k ∧ kFor 0 1 k=0 := by simp [kFor]

theorem ideal_cross (o x a b : Int) :
    TSPred.AmplitudeCentroid.delta o x (x+a+b) -
       TSPred.AmplitudeCentroid.delta o x (x+a) - TSPred.AmplitudeCentroid.delta o x (x+b) = 2*a*b := by
  unfold TSPred.AmplitudeCentroid.delta TSPred.AmplitudeCentroid.square;grind

end TSPred.CosetCentroid
