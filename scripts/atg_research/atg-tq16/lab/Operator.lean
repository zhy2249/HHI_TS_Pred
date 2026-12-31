import Std
namespace TQ16Operator
def form (l r x y:Int) := (y-x)*(y-x)+l*x*x+r*y*y
theorem linear (l r x y:Int) :
 form l r x y=x*((1+l)*x-y)+y*((1+r)*y-x) := by unfold form;grind
theorem flip (l r x y:Int) : form l r x y=form r l y x := by unfold form;grind
theorem square (z:Int) : 0≤z*z := by
 by_cases p:0≤z
 · exact Int.mul_nonneg p p
 · have h:=Int.mul_nonneg (show 0≤-z by omega) (show 0≤-z by omega);grind
theorem nonnegative (l r x y:Int) (a:0≤l) (b:0≤r) : 0≤form l r x y := by
 have q:=Int.mul_nonneg a (square x)
 have v:=Int.mul_nonneg b (square y)
 have c:=square (y-x)
 unfold form;grind
-- f is any univariate prototype of the two-sided factorization, r is the orthogonal penalty
def cost (x y z k:Int):= (x-z)*(x-z)+(y-k)*(y-k)
theorem align (x y z k u v:Int) (norm:z*z+k*k=u*u+v*v) :
 cost x y z k-cost x y u v=2*(x*(u-z)+y*(v-k)) := by unfold cost;grind
theorem polarBound (x y a b:Int) :
 (x*x+y*y)*(a*a+b*b)-(x*a+y*b)*(x*a+y*b)=(x*b-y*a)*(x*b-y*a) := by grind
theorem pairOrthogonal (a b x y:Int) :
 (a*x-b*y)*(a*x-b*y)+(b*x+a*y)*(b*x+a*y)=(a*a+b*b)*(x*x+y*y) := by grind
theorem mismatch (x c u d:Int) :
 (x-c)*(x-c)-(x-c-u)*(x-c-u)-d=2*(x-c)*u-u*u-d := by grind
theorem quantError (n e:Int) :
 (n+e)*(n+e)-n*n=2*n*e+e*e := by grind
theorem round (a:Int) :
 -64≤a-128*((a+64)/128) ∧ a-128*((a+64)/128)≤63 := by omega
theorem width (x:Int) (h:-32768≤x) (k:x≤32767) :
 -2147483648 < 32*512*x+512 ∧ 32*512*x+512 < 2147483647 := by omega
end TQ16Operator
#print axioms TQ16Operator.linear
#print axioms TQ16Operator.flip
#print axioms TQ16Operator.square
#print axioms TQ16Operator.nonnegative
#print axioms TQ16Operator.align
#print axioms TQ16Operator.polarBound
#print axioms TQ16Operator.pairOrthogonal
#print axioms TQ16Operator.mismatch
#print axioms TQ16Operator.quantError
#print axioms TQ16Operator.round
#print axioms TQ16Operator.width
