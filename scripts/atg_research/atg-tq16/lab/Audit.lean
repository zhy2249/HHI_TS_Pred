import Std
namespace TQ16Audit
-- Exact dot-product identity for equal-norm frames on a pair of columns.
def E (a b:Int) := a*a+b*b
theorem orth (a b c d x y r:Int)
 (aa:E a c=r) (bb:E b d=r) (ab:a*b+c*d=0) :
 E (a*x+b*y) (c*x+d*y) = r*E x y := by
 unfold E at *;grind
theorem ridge (a b x y z:Int) :
 E (x-a*z) (y-b*z)=E x y-2*z*(x*a+y*b)+z*z*E a b := by
 unfold E;grind
theorem reflection (a b x y:Int) :
 E (a*x-b*y) (b*x+a*y)=E a b * E x y := by unfold E;grind
theorem curvature (a b u v r s:Int) (hu:u*u+v*v=1)
 (hh:r=a*u+b*v) (k:s=a*v-b*u) : r*r+s*s=a*a+b*b := by grind
theorem activeTest (x y z t:Int) :
 min x y - min x z > t ↔ (min x y > t+x ∨ min x y > t+z) := by omega
-- Discount is only legitimate for labels reachable by actual coefficient words.
theorem paid (c0 c1 c2 c3 fee:Int) (a:c0≤c1) (b:c0≤c2) (c:c0≤c3) :
 c0 - min (min c0 c1) (min c2 c3) = 0 ∧ c0-(c3-fee)≤fee := by omega
theorem lossLimit (lo hi act fee:Int) (a:lo≤act) (b:act≤hi) :
 lo-fee≤act-fee ∧ act-fee≤hi-fee := by omega
theorem robustComparison (u v x y d:Int) (a:-d≤u-x) (b:u-x≤d)
 (c:-d≤v-y) (e:v-y≤d) : (x-y)-2*d≤u-v ∧ u-v≤x-y+2*d := by omega
theorem fractional (p w a b l:Int) (hw:0≤w) (ha:0≤a) (hb:a≤b)
 (hl:0≤l) :
 a*p ≤ a*w*l+b*max 0 (p-w*l) := by
 have t:=Int.mul_nonneg ha (show 0≤max 0 (p-w*l)-(p-w*l) by omega)
 have v:=Int.mul_nonneg (show 0≤b-a by omega) (show 0≤max 0 (p-w*l) by omega)
 have pos:=Int.mul_nonneg hw hl
 grind
theorem safeSkip (x z l:Int) (a:x≤l) (b:l≤z) : min x z=x := by omega
theorem safeRetain (c removed next:Int) (a:removed≤c) (b:next≥c) :
 min removed c≤min next c := by omega
theorem unusableBranch (u v old fee:Int) (p:0≤fee)
 (h:u+fee≥old) (k:v≥old) : min (u+fee) v≥old ∧ u+fee≥u := by omega
theorem asymmetric (l r y x:Int) (h:l≤x) (p:x≤r) :
 l-y≤x-y ∧ x-y≤r-y := by omega
end TQ16Audit
#print axioms TQ16Audit.orth
#print axioms TQ16Audit.ridge
#print axioms TQ16Audit.reflection
#print axioms TQ16Audit.curvature
#print axioms TQ16Audit.activeTest
#print axioms TQ16Audit.paid
#print axioms TQ16Audit.lossLimit
#print axioms TQ16Audit.robustComparison
#print axioms TQ16Audit.fractional
#print axioms TQ16Audit.safeSkip
#print axioms TQ16Audit.safeRetain
#print axioms TQ16Audit.unusableBranch
#print axioms TQ16Audit.asymmetric
