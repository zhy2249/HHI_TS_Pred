import Std
namespace TQ10
-- Integer numerators of a rotation, shared denominator d.
def u (c s x y : Int) := c*x-s*y
def v (c s x y : Int) := s*x+c*y

theorem circle (a b : Int) :
    (a^2-b^2)^2+(2*a*b)^2=(a^2+b^2)^2 := by grind
theorem norm (c s x y : Int) :
    (u c s x y)^2+(v c s x y)^2=(c^2+s^2)*(x^2+y^2) := by unfold u v; grind
theorem adjoint (c s x y a b : Int) :
    x*u c s a b + y*v c s a b = a*(c*x+s*y)+b*(-s*x+c*y) := by
  unfold u v; grind
theorem match_pair (c s d x y a b : Int) (h : c^2+s^2=d^2) :
    (d*x-u c s a b)^2+(d*y-v c s a b)^2 =
    (c*x+s*y-d*a)^2+(-s*x+c*y-d*b)^2 := by
  have hx := congrArg (fun z : Int => z*(x^2+y^2-a^2-b^2)) h
  unfold u v; grind
theorem inverse_pair (c s a b : Int) :
    c*u c s a b+s*v c s a b=(c^2+s^2)*a ∧
    -s*u c s a b+c*v c s a b=(c^2+s^2)*b := by unfold u v; grind
theorem mirror_energy (c s x y : Int) :
    (c*x+s*y)^2+(s*x+c*y)^2=(c^2+s^2)*(x^2+y^2)+4*c*s*x*y := by grind
theorem slant_inverse (c s a b : Int) :
    c*(c*a+s*b)-s*(s*a+c*b)=(c^2-s^2)*a ∧
    c*(s*a+c*b)-s*(c*a+s*b)=(c^2-s^2)*b := by grind
theorem slant_det (m n : Int) (h : m≥64) (i : 0≤n) (j : n≤12) :
    m^2-n^2>2*m*n := by
  have a := Int.mul_nonneg (show 0 ≤ m-64 by omega) (show 0 ≤ m+40 by omega)
  have b := Int.mul_nonneg (show 0 ≤ 12-n by omega) (show 0 ≤ 12+n by omega)
  have d := Int.mul_nonneg (show 0 ≤ m by omega) (show 0 ≤ 12-n by omega)
  grind
theorem lifting_inverse (x y s t : Int) : (t*x+s*y)-s*y=t*x := by omega

def dist (x y a b : Int) := (x-a)^2+(y-b)^2
theorem separator (x y a b c d p q : Int) :
    dist x y a b+p ≤ dist x y c d+q ↔
    p-q ≤ 2*(x*(a-c)+y*(b-d))-(a^2+b^2-c^2-d^2) := by unfold dist; grind
theorem motion (x y a b r t : Int) :
    dist x y a b - dist x y (a+r) (b+t) =
    2*((x-a)*r+(y-b)*t)-r^2-t^2 := by unfold dist; grind
theorem shear_score (x y a b k : Int) :
    dist x y a b - dist x y (a+k*b) b = (2*(x-a)-k*b)*k*b := by unfold dist; grind
theorem steer_incumbent (x y a b c d : Int) (h : a^2+b^2=c^2+d^2) :
    dist x y a b-dist x y c d=2*(x*(c-a)+y*(d-b)) := by unfold dist; grind
-- A rank-one force creates a quadratic loss. The rounding error remains explicit.
theorem rounding (x a t r : Int) :
    (x-(a+t+r))^2-(x-(a+t))^2=r^2-2*r*(x-a-t) := by grind
end TQ10
#print axioms TQ10.circle
#print axioms TQ10.norm
#print axioms TQ10.adjoint
#print axioms TQ10.match_pair
#print axioms TQ10.inverse_pair
#print axioms TQ10.mirror_energy
#print axioms TQ10.slant_inverse
#print axioms TQ10.slant_det
#print axioms TQ10.lifting_inverse
#print axioms TQ10.separator
#print axioms TQ10.motion
#print axioms TQ10.shear_score
#print axioms TQ10.steer_incumbent
#print axioms TQ10.rounding
