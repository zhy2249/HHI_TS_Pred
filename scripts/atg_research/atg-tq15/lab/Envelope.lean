import Std
namespace TQ15Envelope
-- Gain w.r.t. one selected row; a has common positive denominator.
def val (b q a:Int) := 2*b*a-q*a*a
theorem csq (x:Int) : 0≤x*x := by
 by_cases p:0≤x
 · exact Int.mul_nonneg p p
 · have w:=Int.mul_nonneg (show 0≤-x by omega) (show 0≤-x by omega)
   grind
theorem continuous (b q a:Int) :
 q*val b q a≤b*b := by
 have u:=csq (q*a-b)
 unfold val;grind
theorem oneSided (b q a:Int) (hq:0≤q) (ha:0≤a) :
 q*val b q a ≤ (max 0 b)*(max 0 b) := by
 by_cases p:0≤b
 · rw [show max 0 b=b by omega];exact continuous b q a
 · rw [show max 0 b=0 by omega,Int.zero_mul]
   have h:=Int.mul_nonneg (show 0≤-b by omega) ha
   have k:=Int.mul_nonneg hq (csq a)
   have v: val b q a≤0:=by unfold val; grind
   have f:=Int.mul_nonneg hq (show 0≤-val b q a by omega)
   grind
theorem bothSides (b:Int) :
 (max 0 b)*(max 0 b)+(max 0 (-b))*(max 0 (-b))=b*b := by
 by_cases p:0≤b
 · rw [show max 0 b=b by omega,show max 0 (-b)=0 by omega];grind
 · rw [show max 0 b=0 by omega,show max 0 (-b)= -b by omega];grind
theorem oracleChoice (x y t:Int) (h:x≤t) (k:y≤t) : max x y≤t := by omega
theorem proxyGap (x y z:Int) : val x 1 z-val y 1 z=2*(x-y)*z := by
 unfold val;grind
theorem exactRegret (u v:Int) (q:Bool) :
 max u v - (if q then u else v) = if q then max 0 (v-u) else max 0 (u-v) := by
 cases q <;> simp <;> omega
theorem residual (fixed highest fee goal:Int) (p:fixed≤highest)
 (q:highest-fee<goal) : fixed-fee<goal := by omega
end TQ15Envelope
#print axioms TQ15Envelope.csq
#print axioms TQ15Envelope.continuous
#print axioms TQ15Envelope.oneSided
#print axioms TQ15Envelope.bothSides
#print axioms TQ15Envelope.oracleChoice
#print axioms TQ15Envelope.proxyGap
#print axioms TQ15Envelope.exactRegret
#print axioms TQ15Envelope.residual
