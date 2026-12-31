import Std
namespace TQ15Centers
-- Integer identities. Rational coefficients use one common positive denominator.
def gain (h q a:Int) := 2*h*a-q*a*a
theorem expand (h q a b : Int) :
 gain h q (a+b) - gain h q a = 2*(h-q*a)*b-q*b*b := by
 unfold gain;grind
theorem reverse (h q a b : Int) :
 gain h q (a-b) - gain h q a = -(2*(h-q*a)*b)-q*b*b := by
 unfold gain;grind
theorem pair (h q m t : Int) :
 max (gain h q (m+t)) (gain h q (m-t)) - gain h q m =
 max (2*(h-q*m)*t) (-(2*(h-q*m)*t)) - q*t*t := by
 have a:=expand h q m t
 have b:=reverse h q m t
 omega
theorem square (s q t fee:Int) :
 q*(gain s q t-fee) = s*s-q*fee-(q*t-s)*(q*t-s) := by
 unfold gain;grind
theorem cutoff (s q t fee:Int) (hq:0<q) (h:s*s≤q*fee) :
 gain s q t≤fee := by
 have m:=square s q t fee
 have n:0≤(q*t-s)*(q*t-s):=by
   generalize q*t-s=z
   by_cases k:0≤z
   · exact Int.mul_nonneg k k
   · have r:=Int.mul_nonneg (show 0≤-z by omega) (show 0≤-z by omega)
     grind
 apply Classical.byContradiction;intro a
 have p:=Int.mul_pos hq (show 0<gain s q t-fee by omega)
 omega
theorem accurate (s q t fee:Int) (hq:0<q) (h:q*t=s) (a:q*fee<s*s) :
 fee<gain s q t := by
 have m:=square s q t fee
 rw [h, Int.sub_self, Int.zero_mul] at m
 apply Classical.byContradiction;intro b
 have p:=Int.mul_nonneg (Int.le_of_lt hq) (show 0≤fee-gain s q t by omega)
 have k:q*(fee-gain s q t) = -(q*(gain s q t-fee)):=by grind
 omega
theorem scaledCS (x y a b : Int) :
 (x*x+y*y)*(a*a+b*b)-(x*a+y*b)*(x*a+y*b) =
 (x*b-y*a)*(x*b-y*a) := by grind
theorem support (x:Int) (s:Bool) :
 (if s then x else -x)≤max x (-x) := by split <;> omega
theorem realize (x:Int) :
 (if x≥0 then x else -x)=max x (-x) := by split <;> omega
theorem crossing (x y t u :Int) (h:x≥0) (v:t≤u) : x*t+y≤x*u+y := by
 have w:=Int.mul_le_mul_of_nonneg_left v h
 omega
end TQ15Centers
#print axioms TQ15Centers.expand
#print axioms TQ15Centers.reverse
#print axioms TQ15Centers.pair
#print axioms TQ15Centers.square
#print axioms TQ15Centers.cutoff
#print axioms TQ15Centers.accurate
#print axioms TQ15Centers.scaledCS
#print axioms TQ15Centers.support
#print axioms TQ15Centers.realize
#print axioms TQ15Centers.crossing
