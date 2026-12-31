import Std
namespace TQ13Geometry

-- Which terminal can serve either price branch?
def evenPhase (s:Nat) : Nat := s%2
def tick (s m:Nat) := 2*(s%2)+(if (s/2)%2=m%2 then 0 else 1)
def bit (m:Nat) := (m/2)%2
theorem collision (s m:Nat) :
  tick s m=tick s (m+2) ∧ bit m≠bit (m+2) := by
  unfold tick bit;have z : (m+2)%2=m%2 := by omega
  rw [z];omega
theorem common (m:Nat) : (m+4)%2=m%2 ∧ bit (m+4)=bit m := by unfold bit;omega
theorem avoids (a b:Nat) : a%2=b%2 ∧ bit a=bit b ↔ a%4=b%4 := by unfold bit;omega
theorem shifts (m a:Nat) (_h:0<m) (_p:a<2) :
  (2*(m+4)-a)-(2*m-a)=8 := by omega

def sq (x:Int) := x*x
def obj (x y w r:Int) := w*sq (x-y)+r
theorem pair (x y z w r t:Int) :
  obj x y w r - obj x z w t = w*(z-y)*(2*x-y-z)+(r-t) := by
 unfold obj sq;grind
theorem prefer (x y z w r t:Int) :
  obj x z w t ≤ obj x y w r ↔ t-r≤w*(z-y)*(2*x-y-z) := by
  have h:=pair x y z w r t;omega
theorem sacrifice (u b c fee:Int) :
  b - (c+fee) = (u-c) - (u-b) - fee := by omega
theorem decompose (x y z:Int) :
  x-z=(x-y)+(y-z) := by omega
theorem bypass (x y:Int) : x-(min x y+1)=max 0 (x-y)-1 := by omega
theorem mandatory_loss : (0:Int)- (min 0 2+1) = -1 := by decide
theorem searchLeak (a b c:Int) (h:a≥b) : b-c≤a-c := by omega

-- Delayed readout has only a prefix and a single right neighbour.
def code (n:Nat) := min 3 n
def addr (l n r:Nat) := code l+4*code r+16*(n-1)
theorem bound (l n r:Nat) (p:n≤8) : addr l n r<128 := by unfold addr code;omega
theorem decode (l n r:Nat) :
 (addr l n r)%4=code l ∧ (addr l n r)/4%4=code r ∧ (addr l n r)/16=n-1 := by
 unfold addr code;omega
def prev (a b:Nat) := (code a,code b)
def emit (s:Nat×Nat) (next:Nat) := addr s.1 s.2 next
-- A clipped neighbour cannot replace the full central index.
theorem collapse_fails : prev 2 3=prev 2 4 ∧ addr 2 3 0≠addr 2 4 0 := by decide
def delay (a b:Nat) := (code a,b)
theorem delayed (a b c:Nat) : emit (delay a b) c=addr a b c := by
  simp [emit,delay,addr,code]
theorem stable (a b c d:Nat) : code a=code b → addr a c d=addr b c d := by
 intro h;unfold addr;rw[h]
theorem projection (e t w:Int) : w*sq e-w*sq (e-t)=w*(2*e*t-t*t) := by
 unfold sq;grind
theorem robust (l p v:Int) (h:l≥0) (g:p≤0) (c:v≥0) (k:Int) :
 min (2*l*k-v*k*k) (2*p*k-v*k*k)≤0 := by
 have x:0≤k*k:= by
   by_cases a:0≤k
   · exact Int.mul_nonneg a a
   · have f:0≤-k:=by omega
     have u:=Int.mul_nonneg f f
     rw [show -k * -k = k*k by grind] at u
     exact u
 have q:=Int.mul_nonneg c x
 by_cases b:0≤k
 · have r:=Int.mul_nonpos_of_nonpos_of_nonneg g b;grind
 · have r:=Int.mul_nonpos_of_nonneg_of_nonpos h (show k≤0 by omega);grind
theorem exact (a b t:Int) : sq b-a*(2*b*t-a*t*t)=sq (b-a*t) := by unfold sq;grind
end TQ13Geometry
#print axioms TQ13Geometry.collision
#print axioms TQ13Geometry.common
#print axioms TQ13Geometry.avoids
#print axioms TQ13Geometry.shifts
#print axioms TQ13Geometry.pair
#print axioms TQ13Geometry.prefer
#print axioms TQ13Geometry.sacrifice
#print axioms TQ13Geometry.decompose
#print axioms TQ13Geometry.bypass
#print axioms TQ13Geometry.mandatory_loss
#print axioms TQ13Geometry.searchLeak
#print axioms TQ13Geometry.bound
#print axioms TQ13Geometry.decode
#print axioms TQ13Geometry.collapse_fails
#print axioms TQ13Geometry.delayed
#print axioms TQ13Geometry.stable
#print axioms TQ13Geometry.projection
#print axioms TQ13Geometry.robust
#print axioms TQ13Geometry.exact
