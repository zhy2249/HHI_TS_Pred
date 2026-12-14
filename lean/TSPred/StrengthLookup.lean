module
public import TSPred.StrengthEnvelope
@[expose] public section
namespace TSPred.StrengthLookup
open StrongNeighbour

def clip (c p limit : Nat) :=
  if c=0 then (min p limit + 3)/4 else (min p ((limit+1)/2)+1)/2

def inside (x y ex ey : Nat) := decide (0<x ∧ 0<y ∧ x<ex ∧ y<ey)

def position (c l t : Nat) := slot (count active c l t) (count strong c l t)

theorem indexBound (c l t : Nat) : position c l t < 6 := by
  have s:=bounds c l t
  unfold position
  omega

def decompress (j : Nat) (off : Int) := ((j:Int)+off).toNat

/-- The integer promotion of int8_t to int precedes addition. This
    equality checks the offset against the original full Q15 table. -/
theorem exact (j q : Nat) (off : Int) (h : off=(q:Int)-j)
    (a : j<512) (b : q<512) :
    (j:Int)<2^31 ∧ -(2^31)≤(j:Int)+off ∧ (j:Int)+off<2^31 ∧
    decompress j off=q ∧ decompress j off<512 := by
  unfold decompress;omega

def result (select : Nat → Nat → Int) (enabled : Bool)
    (x y ex ey c l t j : Nat) :=
  if !enabled || !inside x y ex ey then j
  else decompress j (select (position c l t) j)

theorem border (select : Nat → Nat → Int) (enabled : Bool)
    (x y ex ey c l t j : Nat) (h : x=0 ∨ y=0 ∨ ex≤x ∨ ey≤y) :
    result select enabled x y ex ey c l t j=j := by
  unfold result inside
  grind

theorem zeroExposure (select : Nat → Nat → Int) (enabled : Bool)
    (x y ex ey c l t j : Nat) (h : count active c l t=0)
    (neutral : select 0 j=0) :
    result select enabled x y ex ey c l t j=j := by
  unfold result
  split
  · rfl
  · simp [position,slot,h,neutral,decompress]

end TSPred.StrengthLookup
