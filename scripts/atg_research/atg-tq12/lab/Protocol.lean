import Std
namespace TQ12Protocol

-- The consumed bit may optionally be inverted at one explicitly transmitted address.
def correct (j : Nat) (l : List Bool) : List Bool :=
 match j,l with
 | 0,xs => xs
 | _,[] => []
 | 1,v::xs => (!v)::xs
 | k+2,v::xs => v::correct (k+1) xs
theorem length (j:Nat) (xs:List Bool) : (correct j xs).length=xs.length := by
 induction xs generalizing j with
 | nil => cases j <;> rfl
 | cons x xs ih =>
   match j with
   | 0 | 1 => rfl
   | k+2 => simp only [correct,List.length_cons,ih]
theorem involution (j:Nat) (xs:List Bool) : correct j (correct j xs)=xs := by
 induction xs generalizing j with
 | nil => cases j <;> rfl
 | cons x xs ih =>
   match j with
   | 0 => rfl
   | 1 => simp [correct]
   | k+2 => simp only [correct,ih]
theorem repair_one (pre rest:List Bool) (b:Bool) :
   correct (pre.length+1) (pre++(!b)::rest)=pre++b::rest := by
 induction pre with
 | nil => simp [correct]
 | cons v xs ih => simp [correct,ih]
theorem reserve_bound (n m x:Nat) (h:4*m≤n) (v:16*n≤x) : m≤x/64 := by omega
theorem one_case (j m x:Nat) (h:j≤m) (b:m≤x/64) (v:x/64<8192) : j<2^13 := by omega
theorem response (x r:Nat) (hs:x%2=1) (hx:r=x/2) : x=2*r+1 := by omega

-- Feasibility and cost for an xor sum of binary independently priced toggles.
def combine (l:List (Bool × Nat)) := l.foldr (fun a s => a.1 ^^ s) false
def price (l:List (Bool × Nat)) := l.foldr (fun a s => (if a.1 then a.2 else 0)+s) 0
theorem needReal (l:List (Bool × Nat)) (h:combine l=true) :
    ∃ d, (true,d)∈l ∧ d≤price l := by
 induction l with
 | nil => simp [combine] at h
 | cons a xs ih =>
   rcases a with ⟨b,c⟩
   cases b with
   | false =>
     have q:combine xs=true := by simpa [combine] using h
     obtain ⟨d,t,y⟩:=ih q
     exact ⟨d,List.mem_cons_of_mem _ t,by simpa [price] using y⟩
   | true =>
     exact ⟨c,by simp,by simp [price]⟩
theorem forced_cost (l:List (Bool × Nat)) (d:Nat) (h:combine l=true)
    (low:∀ a ∈ l, d≤a.2) : d≤price l := by
   obtain ⟨r,f,g⟩:=needReal l h
   exact Nat.le_trans (low _ f) g
theorem exact_toggle (x:Nat) : combine [(true,x)]=true ∧ price [(true,x)]=x := by simp [combine,price]

-- Switching feasibility is stricter than a bound on scalar cost error.
theorem wrongAnswer (a b:Bool) (h:a≠b) :
   ∀ g : Nat → Bool, ∀ t, g t=a → g t≠b := by grind
theorem fixedPrice (old now rs rt : Int) (e : old=now) (h:rs=rt) :
    (old-rs)-(now-rt)=0 := by omega
theorem twoSided (left right a b eps : Int)
   (l: -eps≤left-a ∧ left-a≤eps) (r: -eps≤right-b ∧ right-b≤eps) :
   -2*eps≤(left-right)-(a-b) ∧ (left-right)-(a-b)≤2*eps := by omega
theorem activeGain (old desired fee fixed: Int) :
 (old - min old (desired-fixed)) - fee = max 0 (old-desired+fixed)-fee := by omega
end TQ12Protocol
#print axioms TQ12Protocol.length
#print axioms TQ12Protocol.involution
#print axioms TQ12Protocol.repair_one
#print axioms TQ12Protocol.reserve_bound
#print axioms TQ12Protocol.one_case
#print axioms TQ12Protocol.response
#print axioms TQ12Protocol.needReal
#print axioms TQ12Protocol.forced_cost
#print axioms TQ12Protocol.exact_toggle
#print axioms TQ12Protocol.wrongAnswer
#print axioms TQ12Protocol.fixedPrice
#print axioms TQ12Protocol.twoSided
#print axioms TQ12Protocol.activeGain
