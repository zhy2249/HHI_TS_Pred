module
public import TSPred.EdgeSupport
public import TSPred.TemporalEvidence
public import TSPred.BracketOdds
@[expose] public section
namespace TSPred.CausalGate

/-- One state per physical CBF family. No carry into a different picture.
    Values are cumulative Q15 prices, quantized only for the next forecast. -/
def start (oldPic nowPic : Int) (s : Int) := if oldPic=nowPic then s else 0
def advance (s : Int) (old new : Nat) : Int :=
  max (-(2^63)) (min (2^63-1) (s+(old:Int)-new))

theorem normal (s : Int) (old new : Nat)
    (lo : -(2^63) ≤ s+old-new) (hi : s+old-new < 2^63) :
    advance s old new = s+old-new := by unfold advance; omega

theorem saturated (s : Int) (old new : Nat) :
    -(2^63) ≤ advance s old new ∧ advance s old new < 2^63 := by unfold advance; omega

def W := 2^24
def forecast (mantissa : Nat → Nat) (s : Int) (j q : Nat) : Nat :=
  let w:=TemporalEvidence.weight mantissa s
  ((W-w)*(64*j+32)+w*(64*q+32)+W/2)/W/64

theorem valid (mantissa : Nat → Nat) (s : Int) (j q : Nat) (hj : j<512) (hq : q<512) :
    forecast mantissa s j q < 512 := by
  let w := TemporalEvidence.weight mantissa s
  have b : w≤W := by
    unfold w TemporalEvidence.weight
    split
    · exact TemporalEvidence.minority_bound _ _
    · exact Nat.sub_le _ _
  have left:=Nat.mul_le_mul_left (W-w) (show 64*j+32 ≤ 32736 by omega)
  have right:=Nat.mul_le_mul_left w (show 64*q+32 ≤ 32736 by omega)
  change ((W-w)*(64*j+32)+w*(64*q+32)+W/2)/W/64 < 512
  unfold W at *
  omega

/-- Ideal path probabilities only. On a known actual bin, a and b are
    the two experts' past likelihood masses before that event. -/
def product (xs : List (Nat × Nat)) (a b : Nat) : Nat :=
  match xs with
  | [] => a+b
  | (u,v)::tail => product tail (a*u) (b*v)

theorem law (xs : List (Nat × Nat)) (a b : Nat) :
    product xs a b = a*(xs.map Prod.fst).prod + b*(xs.map Prod.snd).prod := by
  induction xs generalizing a b with
  | nil => simp [product]
  | cons x xs ih =>
    rcases x with ⟨u,v⟩
    simp [product,ih,Nat.mul_assoc]

/-- With equal initial masses the unrounded predictive product is at
    least half of either expert's product. Q15 propagation and midpoint
    rounding require a measured error term and do not inherit the bound. -/
theorem protected_path (xs : List (Nat × Nat)) :
    max (xs.map Prod.fst).prod (xs.map Prod.snd).prod ≤ product xs 1 1 := by
  rw [law]
  omega

end TSPred.CausalGate
