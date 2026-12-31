import Std

namespace TQ9Cost
-- All squares and prices in a common integer scale. No claim about CABAC precision.
def j (w x y r : Int) : Int := w*(x-y)^2+r
def shiftGain (w e h : Int) := w*h*(2*e-h)

theorem cross (w x l u p q : Int) :
    j w x u q ≤ j w x l p ↔ q-p ≤ w*(u-l)*(2*x-l-u) := by unfold j; grind
theorem shift (w x y r h : Int) :
    j w x y r - j w x (y+h) r = shiftGain w (x-y) h := by
  unfold j shiftGain; grind
theorem rejection (v w x l u p q continuation : Int)
    (h : q-p ≥ w*(u-l)*(2*x-l-u)) :
    v+j w x l p+continuation ≤ v+j w x u q+continuation := by
  unfold j; grind
theorem miss (v w x l u p q e f cost : Int)
    (hd : f-e ≥ -cost) (h : q-p ≥ w*(u-l)*(2*x-l-u)+cost) :
    v+j w x l p+e ≤ v+j w x u q+f := by unfold j; grind

def reward (b a h : Int) := 2*b*h-a*h^2
theorem centroid (b a h g : Int) (opt : b=a*g) :
    reward b a g - reward b a h = a*(h-g)^2 := by
  unfold reward; subst b; grind

theorem active_nonnegative (w e h : Int) (hw : 0<w) (hh : h>0) :
    shiftGain w e h ≥ 0 ↔ 2*e ≥ h := by
  have t := Int.mul_pos hw hh
  unfold shiftGain
  constructor
  · intro p
    apply Classical.byContradiction
    intro u
    have g : 0 < h-2*e := by omega
    have v := Int.mul_pos t g
    have : w*h*(h-2*e)= -(w*h*(2*e-h)) := by grind
    omega
  · intro p; exact Int.mul_nonneg (by omega) (by omega)

theorem robust_right (a b c x : Int) (bc : b ≤ c) (hx : 0 ≤ x) :
    min (reward b a x) (reward c a x) = reward b a x := by
  have e := Int.mul_nonneg (show 0 ≤ c-b by omega) hx
  have h : (c-b)*x=c*x-b*x := by grind
  unfold reward; rw [show 2*b*x=2*(b*x) by grind, show 2*c*x=2*(c*x) by grind]
  omega
theorem robust_left (a b c x : Int) (bc : b ≤ c) (hx : x ≤ 0) :
    min (reward b a x) (reward c a x) = reward c a x := by
  have e := Int.mul_nonneg (show 0 ≤ c-b by omega) (show 0 ≤ -x by omega)
  have h : (c-b)*(-x)=b*x-c*x := by grind
  unfold reward; rw [show 2*b*x=2*(b*x) by grind, show 2*c*x=2*(c*x) by grind]
  omega

theorem opposed (a b c x : Int) (ha : 0 ≤ a) (hb : b ≤ 0) (hc : 0 ≤ c) :
    min (reward b a x) (reward c a x) ≤ 0 := by
  have sq : 0 ≤ x^2 := by
    by_cases h : x≥0
    · have m := Int.mul_nonneg h h
      have : x^2=x*x := by grind
      omega
    · have t : 0 ≤ -x := by omega
      have u := Int.mul_nonneg t t
      have : x^2=(-x)*(-x) := by grind
      omega
  have v := Int.mul_nonneg ha sq
  by_cases h : x≥0
  · rw [robust_right a b c x (by omega) h]
    have k := Int.mul_nonneg (show 0 ≤ -2*b by omega) h
    have : -2*b*x= -(2*b*x) := by grind
    unfold reward; omega
  · rw [robust_left a b c x (by omega) (by omega)]
    have k := Int.mul_nonneg (show 0 ≤ 2*c by omega) (show 0 ≤ -x by omega)
    have : 2*c*(-x)= -(2*c*x) := by grind
    unfold reward; omega

-- The two cheapest labels of adjacent phases near the new threshold still exist.
def startIndex (u : Int) := max 1 ((u-5)/4)
theorem short_pair (u : Int) (h : u<7) : startIndex u=1 := by unfold startIndex; omega
theorem four_classes (v n : Int) (h : v ≤ n) (k : n < v+4) (m : Int)
    (a : v ≤ m) (b : m < v+4) (p : n%4=m%4) : n=m := by omega
theorem coverage (v r : Int) :
    v ≤ v+(r-v)%4 ∧ v+(r-v)%4<v+4 ∧ (v+(r-v)%4)%4=r%4 := by omega

-- No increase in abstract branch checks. a is near in old, b in the new.
theorem savings (n a b : Nat) (h : a≤b) (g : b≤n) :
   (8*a+12*(n-a)) = (8*b+12*(n-b))+4*(b-a) ∧
   (2*a+4*(n-a)) = (2*b+4*(n-b))+2*(b-a) := by omega

-- Normalization constants MUST be retained when alternate paths use different states.
theorem offset_invariant (a b e : Int) : (a+e ≤ b+e) ↔ a≤b := by omega
theorem offsets_reverse :
    (2:Int)<4 ∧ (2:Int)+3 > 4+0 := by decide
end TQ9Cost
#print axioms TQ9Cost.cross
#print axioms TQ9Cost.shift
#print axioms TQ9Cost.rejection
#print axioms TQ9Cost.miss
#print axioms TQ9Cost.centroid
#print axioms TQ9Cost.active_nonnegative
#print axioms TQ9Cost.robust_right
#print axioms TQ9Cost.robust_left
#print axioms TQ9Cost.opposed
#print axioms TQ9Cost.short_pair
#print axioms TQ9Cost.four_classes
#print axioms TQ9Cost.coverage
#print axioms TQ9Cost.savings
#print axioms TQ9Cost.offset_invariant
#print axioms TQ9Cost.offsets_reverse
