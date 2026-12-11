module
public import TSPred.AmplitudeCentroid
/-! R37: true 8-bit samples represented on the internal 10-bit lattice.
    Source samples in diagnostics must be multiples of four. Physical decoding
    requires only the announced lattice and the current reconstructed image. -/
@[expose] public section
namespace TSPred.LatticeConsensus
open TSPred.AmplitudeCentroid

def nearest (x : Nat) : Option Nat :=
  if 1020≤x then some 255 else if x%4=2 then none else some ((x+2)/4)

def axis (a b : Nat) : Option Nat := do
  let x ← nearest a
  let y ← nearest b
  if (x+y)%2=0 then return 4*((x+y)/2) else none

def consensus (a b : Option Nat) : Option (Nat×Nat) :=
  match a,b with
  | some x,some y => if x=y then some (x,2) else none
  | some x,none | none,some x => some (x,1)
  | _,_ => none

theorem unique_neighbor {obs source : Nat} (bound : source≤255) (bounded : obs+2>4*source ∧ 4*source+2>obs) :
    nearest obs = some source := by
  have untied : obs%4 ≠ 2 := by omega
  have value : (obs+2)/4=source := by omega
  by_cases h : 1020≤obs
  · have eq : source=255 := by omega
    simp [nearest,h,eq]
  · simp [nearest,h,untied,value]

theorem affine_recovery {a b l r x : Nat} (bl : l≤255) (br : r≤255) (left : a+2>4*l ∧ 4*l+2>a) (right : b+2>4*r ∧ 4*r+2>b)
    (affine : l+r=2*x) : axis a b = some (4*x) := by
  simp [axis,unique_neighbor bl left,unique_neighbor br right,affine]

theorem two_axes (a b y : Nat) (h : a=y) (v : b=y) :
    consensus (some a) (some b)=some (y,2) := by simp [consensus,h,v]

def round4 (x : Int) := if x<0 then -((-x+2)/4) else (x+2)/4
def derived (lo hi x proposal k : Int) := clamp lo hi (x+round4 (k*(proposal-x)))

theorem full_value (lo hi x y : Int) (valid : lo≤y ∧ y≤hi) : derived lo hi x y 4=y := by
  unfold derived clamp round4
  split <;> omega

/-- In the symmetric two-sided geometric error model, after observing phase one,
    summing the negative and positive geometric tails gives the following
    polynomial identity (denominators are positive for 0≤rho<1). x=rho². -/
theorem phase_identity (x : Rat) :
    (3*x-1+(x-3)*x*x)*(1+x) = -(1-x)*(1-x)*(1-x*x) := by grind

end TSPred.LatticeConsensus
