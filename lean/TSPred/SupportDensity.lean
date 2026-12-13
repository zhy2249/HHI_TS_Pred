module
public import TSPred.PrefixInnovation
@[expose] public section
namespace TSPred.SupportDensity
open PrefixInnovation

/-- Same R85 support class, area n in 4x4 grid sites. For adjacent POC
    pairs, the left count already enters R82. Only the active future
    endpoint supplies a new within-class measurement. When farther away
    both active endpoints contribute symmetrically. Zero means no contrast. -/
def group (adjacent : Bool) (l r : Nat) : Nat :=
  if adjacent then if r=0 then 0 else if l=0 then 1 else 3
  else if l+r=0 then 0 else if l=0 ∨ r=0 then 5 else 6

def count (adjacent : Bool) (l r : Nat) := if adjacent then r else l+r
def exposure (g n : Nat) := if g=6 then 2*n else n
def density (k d : Nat) := (1024*k + d/2)/d

theorem geometry (a : Bool) (l r n : Nat) (hl : l≤n) (hr : r≤n)
    (active : group a l r ≠ 0) :
    0<count a l r ∧ count a l r ≤ exposure (group a l r) n := by
  unfold group count exposure at *
  cases a <;> simp at * <;> grind

theorem exchange (l r : Nat) :
    group false l r=group false r l ∧ count false l r=count false r l := by
  unfold group count
  grind

theorem range (k d : Nat) (h : k≤d) (pos : 0<d) :
    density k d ≤ 1024 := by
  unfold density
  apply Nat.le_of_lt_succ
  rw [Nat.div_lt_iff_lt_mul pos]
  omega

/-- l and h denote likelihood masses of the low and high activity
    states, given a fixed area and known nonempty endpoints. At constant
    exposure, replacing a 0 by a 1 tilts odds by a larger factor for
    the more active state. A common count multiplicity cancels. -/
theorem adjacentOdds (l h a b x y : Int) :
    (l*a*x + h*b*y)*(l+h) - (l*x+h*y)*(l*a+h*b)
      = l*h*(b-a)*(y-x) := by grind

theorem order (l h a b x y : Int) (hl : 0≤l) (hh : 0≤h) (tilt : a≤b) (skip : y≤x) :
    (l*a*x + h*b*y)*(l+h) ≤ (l*x+h*y)*(l*a+h*b) := by
  have m:=adjacentOdds l h a b x y
  have n:=Int.mul_nonneg (Int.mul_nonneg (Int.mul_nonneg hl hh) (show 0≤b-a by omega))
     (show 0≤x-y by omega)
  have e : l*h*(b-a)*(x-y) = -(l*h*(b-a)*(y-x)) := by grind
  omega

/-- Group statistics use v=p(1024-p). W is the sum of v and H the sum
    of v*z. Integer centring preserves the group intercept up to half
    of a density unit. -/
def centered (h w c : Int) := 0<w ∧ w*(2*c-1) ≤ 2*h ∧ 2*h ≤ w*(2*c+1)
theorem residue (h w c : Int) (ok : centered h w c) :
    -w ≤ 2*(h-w*c) ∧ 2*(h-w*c) ≤ w := by
  unfold centered at ok
  grind

theorem centreCost (h w c : Int) (ok : centered h w c) (t : Int) :
    w*c*c - 2*h*c ≤ w*t*t - 2*h*t := by
  obtain ⟨pos,lo,hi⟩:=ok
  have eq : (w*t*t-2*h*t)-(w*c*c-2*h*c)=(t-c)*(w*(t+c)-2*h) := by grind
  rcases Int.lt_trichotomy c t with lt|rfl|gt
  · have b:=Int.mul_le_mul_of_nonneg_left (show 2*c+1≤t+c by omega) (show 0≤w by omega)
    have := Int.mul_nonneg (show 0≤t-c by omega) (show 0≤w*(t+c)-2*h by omega)
    omega
  · exact Int.le_refl _
  · have b:=Int.mul_le_mul_of_nonneg_left (show t+c≤2*c-1 by omega) (show 0≤w by omega)
    have := Int.mul_nonneg_of_nonpos_of_nonpos (show t-c≤0 by omega) (show w*(t+c)-2*h≤0 by omega)
    omega

/-- With the exact centre H/W a common nuisance proportional to v has
    zero leverage. For the rounded deployment centre the prior theorem
    bounds the residual leverage. -/
theorem cancel (rz r w h drift : Int) :
    w*(rz+drift*h)-h*(r+drift*w) = w*rz-h*r := by grind

def offer (j z c k : Int) := target ⟨1,z-c⟩ j k
theorem bounded (j z c k : Int) (row : 0≤j ∧ j<512) (a : 0≤z ∧ z≤1024)
    (b : 0≤c ∧ c≤1024) (gain : k.natAbs≤1073741824) :
    0≤offer j z c k ∧ offer j z c k<512 ∧
    (k*(z-c)*variance j).natAbs+4294967296 < 2^63 := by
  exact ⟨(legal _ _ _).1,(legal _ _ _).2,safe64 _ _ _ row (by omega) gain⟩

end TSPred.SupportDensity
