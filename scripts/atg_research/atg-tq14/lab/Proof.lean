import Std
namespace TQ14Proof

def step (a b x:Nat) := (a+b+x)%2
def pick (x:Nat) := if x=0 then (0:Nat) else 1
theorem allowance (k t:Nat) (g:t≤k) : t+(k-t)=k := by omega
theorem protection (a b c:Nat) (p:a+b=c) (g:c≤7) : min a 7 + min b 7=c := by omega
theorem unitCost (n t k : Nat) (h:k≤t) (q:t≤n) : (n-k)-(t-k)=n-t := by omega
theorem notSameK : pick 2+pick 0≠pick 1+pick 1 := by decide
theorem clipped (a b:Nat) (p:a+b≤7) : min a 7+min b 7=a+b := by omega
theorem prefixCounter :
  ((10:Nat)-1≥8 ∧ 10-(1+2)<8) ∧ ((1+0)+(1+2)=(1+1)+(1+1)) := by decide

-- Generic min-plus composition with equal DQ exit. Entry and exit are public.
def entry (c:Nat→Nat→Int) (i t:Nat) := c i t
def tight (f:Nat→Int) (i:Nat) := ∀j, f i≤f j
theorem additive (u v:Nat→Int) (a b:Nat) (hu:tight u a) (hv:tight v b) :
  ∀x y,u a+v b≤u x+v y := by
  intro x y; have g:=hu x;have h:=hv y;omega
theorem pathBound (f g:Nat→Int) (s t:Nat) (r:Int)
 (q:f s≤f t) (u:g s≤g t+r) : f s+g s≤f t+g t+r := by omega
theorem chargeOnce (x y fee:Int) : min (x+fee) (y+fee)=min x y+fee := by omega
theorem localPaid (x y e f:Int) :
 min (x+e) (y+f)≤x+e ∧ min (x+e) (y+f)≤y+f := by omega
theorem topExchange (a b old new:Int) (e:b≥a) :
 (new+old)-(a+old) ≥ (new+old)-(b+old) := by omega
theorem regret (a b r s e:Int) (h:a+r≤b+s) (f:r-s≥-e) : a-b≤e := by omega

abbrev W := Bool×Bool
def T (s:W) (x:Bool) : W := (s.2 ^^ x,s.1)
def run (s:W) (l:List Bool) := l.foldl T s
-- (parity of the 1st,3rd,... positions, parity of the 2nd,4th,...)
def oddEven : List Bool → W
 | [] => (false,false)
 | p::ps => (p ^^ (oddEven ps).2,(oddEven ps).1)
def join (s:W) (h:W) (odd:Bool) : W :=
 if odd then (s.2 ^^ h.1,s.1 ^^ h.2) else (s.1 ^^ h.2,s.2 ^^ h.1)
theorem formula (s:W) (l:List Bool) :
  run s l = join s (oddEven l) (decide (l.length%2=1)) := by
 induction l generalizing s with
 | nil => cases s;simp [run,join,oddEven]
 | cons p ps ih =>
   change run (T s p) ps=_
   rw [ih,List.length_cons,oddEven]
   by_cases k:ps.length%2=1
   · have z:(ps.length+1)%2≠1:=by omega
     simp [join,T,k,z]
   · have z:(ps.length+1)%2=1:=by omega
     simp [join,T,k,z]
theorem exactEq (s:W) (l r:List Bool) (len:l.length=r.length) :
  run s l=run s r ↔ oddEven l=oddEven r := by
 rw [formula,formula s r,len]
 generalize oddEven l=a;generalize oddEven r=b
 rcases a with ⟨a,c⟩;rcases b with ⟨b,d⟩
 cases z:decide (r.length%2=1) <;> simp [join] <;>grind
end TQ14Proof
#print axioms TQ14Proof.allowance
#print axioms TQ14Proof.protection
#print axioms TQ14Proof.unitCost
#print axioms TQ14Proof.notSameK
#print axioms TQ14Proof.clipped
#print axioms TQ14Proof.prefixCounter
#print axioms TQ14Proof.additive
#print axioms TQ14Proof.pathBound
#print axioms TQ14Proof.chargeOnce
#print axioms TQ14Proof.localPaid
#print axioms TQ14Proof.topExchange
#print axioms TQ14Proof.regret
#print axioms TQ14Proof.formula
#print axioms TQ14Proof.exactEq
