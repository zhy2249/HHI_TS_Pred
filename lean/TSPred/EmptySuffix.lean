module
public import Std
@[expose] public section
namespace TSPred.EmptySuffix

/-- k is the odds multiplier for the distinguished all-zero continuation. -/
def norm (k z : Rat) := 1+(k-1)*z
theorem zero_edge (k p tail : Rat) :
    (1-p)*norm k tail = norm k ((1-p)*tail)-p := by unfold norm;grind
theorem mass (k z : Rat) : norm k z=(1-z)+k*z := by unfold norm;grind

def emptyMass : List Rat → Rat
  | []=>1
  | p::tail=>(1-p)*emptyMass tail
def zeroNum (k : Rat) : List Rat → Rat
  | []=>1
  | p::tail=>(1-p)*norm k (emptyMass tail)*zeroNum k tail
def zeroDen (k : Rat) : List Rat → Rat
  | []=>1
  | p::tail=>norm k (emptyMass (p::tail))*zeroDen k tail

/-- The product of all normalized zero-edge probabilities is exactly the
    reweighted atom. Cross multiplication avoids division at degenerate
    endpoints; actual k>0 and legal probabilities make all factors positive. -/
theorem telescopes (k : Rat) (ps : List Rat) :
    zeroNum k ps * norm k (emptyMass ps) = k*emptyMass ps*zeroDen k ps := by
  induction ps with
  | nil=>simp [zeroNum,zeroDen,emptyMass,norm];grind
  | cons p ps ih=>
    simp only [zeroNum,zeroDen,emptyMass]
    grind

def q := 32768
def midpoint (raw : Nat) := 64*(raw/64)+32
def zeroStep (p z : Nat) := ((q-p)*z+q/2)/q
def suffix : List Nat → Nat
  | [] => q
  | r::tail => zeroStep (midpoint r) (suffix tail)

theorem step_legal (p z : Nat) (hz:z≤q) : zeroStep p z ≤ q-p := by
  have h:=Nat.mul_le_mul_left (q-p) hz
  unfold zeroStep q at *;omega

theorem prefix_legal (rs : List Nat) : suffix rs ≤ q := by
  induction rs with
  | nil=>simp [suffix]
  | cons r xs ih =>
    unfold suffix
    have m:=Nat.mul_le_mul_left (q-midpoint r) ih
    unfold zeroStep q at *;omega

def adjust (raw z : Nat) (h : Int) :=
  let p:=midpoint raw
  let lo:=(256-h).toNat
  let hi:=(256+h).toNat
  let den:=lo*(q-z)+hi*z
  let next:=min (q-1) (max 1 ((p*lo*q+den/2)/den))
  if next/64=raw/64 then raw else next

theorem identity (raw z : Nat) (hp:raw<q) (hz:z≤q) : adjust raw z 0=raw := by
  have den : 256*(q-z)+256*z=8388608 := by unfold q at *;omega
  unfold adjust
  simp only [Int.sub_zero,Int.add_zero]
  change (if min (q-1) (max 1 ((midpoint raw*256*q+(256*(q-z)+256*z)/2)/(256*(q-z)+256*z)))/64=raw/64 then raw else _) = raw
  rw [den]
  unfold midpoint q at *;split <;> omega

end TSPred.EmptySuffix
