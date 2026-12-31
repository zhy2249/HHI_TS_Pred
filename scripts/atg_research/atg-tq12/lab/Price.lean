import Std
namespace TQ12Price

-- Costs of answering a fair one-bit query by two disjoint words, or one plus a prefix.
def best (d : Int) := min 2 d
theorem pure (d : Int) (u : 0≤d) : 0≤best d ∧ best d≤2 := by unfold best;omega
theorem profitable (d : Int) : best d<2 ↔ d<2 := by unfold best;omega
theorem label_cost (d p q : Int) (u : 0≤p) (v : d≤q) :
   best d≤p+q := by unfold best;omega
theorem collision (d p q : Int) (u : p≥1) (v : q≥1) :
   best d≤p+q := by unfold best;omega
theorem attained (d : Int) : best d=2 ∨ best d=d := by unfold best;omega

-- Equal-weight suffix trees. Dyadic dual certificate valid at every integer depth.
theorem powers (k:Nat) : (k:Int)+1 ≤ (2:Int)^k := by
 induction k with
 | zero => decide
 | succ k ih => rw [Int.pow_succ];omega
theorem deep (k:Nat) : 2≤(k:Int)+ (if k=0 then 2 else 1) := by split <;>omega
theorem dual (d h : Nat) :
  ((h:Int)+2-d)*2^d ≤ (2:Int)^(h+1) := by
 by_cases e : d≤h+1
 · have a := Int.mul_le_mul_of_nonneg_right (powers (h+1-d)) (show 0≤(2:Int)^d by have := powers d;omega)
   rw [← Int.pow_add,show h+1-d+d=h+1 by omega] at a
   rw [show (h:Int)+2-d=↑(h+1-d:Nat)+1 by omega]
   exact a
 · have a: (h:Int)+2-d≤0 := by omega
   have p:=Int.mul_nonpos_of_nonpos_of_nonneg a (show 0≤(2:Int)^d by have := powers d;omega)
   exact Int.le_trans p (by have := powers (h+1);omega)
def levelPrice (n h:Nat) : Int := n*(h:Int)+2*((n:Int)-(2:Int)^h)
theorem sibling (n h:Nat) : levelPrice (n+1) h-levelPrice n h=(h:Int)+2 := by
  unfold levelPrice;grind
theorem doubling (h:Nat) : levelPrice (2^(h+1)) h=levelPrice (2^(h+1)) (h+1) := by
  unfold levelPrice;simp only [Int.natCast_pow,Int.pow_succ];grind
theorem slots (n h:Nat) (p:2^h≤n) (q:n<2^(h+1)) :
   (2^(h+1)-n)+(2*(n-2^h))=n ∧ 2*(2^(h+1)-n)+2*(n-2^h)=2^(h+1) := by
  rw [Nat.pow_succ] at *;omega
theorem exchange (p q : Int) (h : p<q) (v : Int) : v-q+p<v := by omega
theorem nonadditivity (g h : Int) : (g+h)-h=g := by omega
theorem fairNet (p : Int) : 2-best p=max 0 (2-p) := by unfold best;omega
theorem propagate (s loss n : Int) (h : loss≤n) : s-loss≥s-n := by omega
theorem robust (s fee h e : Int) (u:e≤h) (v:s>h+fee) : s-e-fee>0 := by omega
theorem mix (a b c : Int) : (a-b)+(b-c)=a-c := by omega
theorem pay (s d p f : Int) : s-(d+p)-f=s-p-d-f := by omega
theorem overcount (s d r b : Int) (g:0<b) : s-d-r+b>s-d-r := by omega
theorem threshold (price bits : Int) (h:0<bits) :
     price*500≥bits → 0<price := by omega
end TQ12Price
#print axioms TQ12Price.pure
#print axioms TQ12Price.profitable
#print axioms TQ12Price.label_cost
#print axioms TQ12Price.collision
#print axioms TQ12Price.attained
#print axioms TQ12Price.powers
#print axioms TQ12Price.deep
#print axioms TQ12Price.dual
#print axioms TQ12Price.sibling
#print axioms TQ12Price.doubling
#print axioms TQ12Price.slots
#print axioms TQ12Price.exchange
#print axioms TQ12Price.nonadditivity
#print axioms TQ12Price.fairNet
#print axioms TQ12Price.propagate
#print axioms TQ12Price.robust
#print axioms TQ12Price.mix
#print axioms TQ12Price.pay
#print axioms TQ12Price.overcount
#print axioms TQ12Price.threshold
