module
public import TSPred.SuffixPool
@[expose] public section
namespace TSPred.EdgeSupport

/-- v is the R82 4x4 peak byte. The two chroma fields are pooled, so a
    joint CbCr residual carried exclusively by Cb is not treated as silence. -/
def active (family v : Nat) : Bool :=
  if family=1 then v%64 != 0 else if family=2 then v%4 != 0 else (v/4)%16 != 0

def vote (family : Nat) : Option Nat → Int
  | none => 0
  | some v => if active family v then 1 else -1

def code (family : Nat) (l t : Option Nat) :=
  (3 - vote family l - vote family t).toNat

theorem vote_bounds (f : Nat) (v : Option Nat) :
    -1 ≤ vote f v ∧ vote f v ≤ 1 := by
  cases v <;> simp only [vote] <;> grind

theorem code_domain (f : Nat) (l t : Option Nat) :
    1 ≤ code f l t ∧ code f l t ≤ 5 := by
  have := vote_bounds f l
  have := vote_bounds f t
  unfold code
  omega

theorem joint (f y a : Nat) (chroma : f=3 ∨ f=4) (luma : y<4) (amp : 1≤a ∧ a<4) :
    active f (y+4*a) = true ∧ active f (y+16*a) = true := by
  simp [active,show f≠1 by omega,show f≠2 by omega]
  omega

/-- In a two-state exchangeable support model, the conditional target
    probability rises after observing a hit rather than a miss. a,b are
    the masses after all previously available side observations. -/
theorem contrast (a b x y u v d : Int) :
    (a*x*u+b*y*v)*(a*(d-x)+b*(d-y)) -
      (a*(d-x)*u+b*(d-y)*v)*(a*x+b*y) =
    d*a*b*(x-y)*(u-v) := by grind

theorem ordered (a b x y u v d : Int) (pa : 0≤a) (pb : 0≤b) (pd : 0≤d)
    (sensor : y≤x) (target : v≤u) :
    (a*(d-x)*u+b*(d-y)*v)*(a*x+b*y) ≤
    (a*x*u+b*y*v)*(a*(d-x)+b*(d-y)) := by
  have h := contrast a b x y u v d
  have pos := Int.mul_nonneg (Int.mul_nonneg (Int.mul_nonneg (Int.mul_nonneg pd pa) pb)
    (show 0≤x-y by omega)) (show 0≤u-v by omega)
  omega

/-- The observed prior row may already react to the adjacent activity.
    The sign of this cross-product, not raw correlation, decides whether
    the residual correction is ordered. -/
theorem residual (a b p z x y q w : Int) :
    (a*z)*(y*q)-(x*w)*(b*p) = (a*y-x*b)*z*q - x*b*(p*w-z*q) := by grind

end TSPred.EdgeSupport
