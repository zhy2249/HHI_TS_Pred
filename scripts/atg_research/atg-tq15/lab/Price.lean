import Std
namespace TQ15Price
-- Signed benefit in a common, exact fixed-point unit.
def excess (x y : Int) := max (x-y) 0
def whole (A B P Q : Int) := min (A+P) (B+Q)
theorem one (a b : Int) :
 max a b = a + excess b a ∧ max a b = b + excess a b := by
 unfold excess; omega
theorem twoLists (a b x y p q : Int) (u : x=a+p) (v : x=b+q) :
 x-max a b-y = min p q-y := by omega
def tot (s : List (Int×Int)) (f : Int → Int → Int) :=
 (s.map (fun p => f p.1 p.2)).sum
theorem left (s : List (Int×Int)) :
 tot s max = tot s (fun a _ => a) + tot s (fun a b => excess b a) := by
 induction s with
 | nil => rfl
 | cons a l ih =>
   simp [tot] at ih ⊢
   have h := one a.1 a.2
   omega
theorem right (s : List (Int×Int)) :
 tot s max = tot s (fun _ b => b) + tot s excess := by
 induction s with
 | nil => rfl
 | cons a l ih =>
   simp [tot] at ih ⊢
   have h := one a.1 a.2
   omega
theorem bilateral (s : List (Int×Int)) (fee:Int) :
 tot s max - max (tot s (fun a _ => a)) (tot s (fun _ b => b)) - fee =
 min (tot s excess) (tot s (fun a b => excess b a)) - fee := by
 have u:=left s
 have v:=right s
 omega
theorem fixedBetter (a b r t p q : Int) (ha:a≤r) (hb:b≤r)
 (h:t=a+p) (k:t=b+q) : t-r ≤ min p q := by omega
theorem near (x y a b t : Int) (p:-t ≤ a-b) (q:a-b≤t) :
 -t ≤ max (x-a) (y-b) + a - max x y ∧
 max (x-a) (y-b) + a - max x y ≤ t := by omega
theorem feeBound (a b c :Int) (h:a≤b) (k:a≤c) :
 max 0 (b-c)≤b-a := by omega
theorem reserve (d c : Int) (u : 0≤c) (v:c≤d) (h:0<d) :
 0≤d-c ∧ d-c≤d ∧ (d≤1 → d-1≤0) := by omega
end TQ15Price
#print axioms TQ15Price.one
#print axioms TQ15Price.twoLists
#print axioms TQ15Price.left
#print axioms TQ15Price.right
#print axioms TQ15Price.bilateral
#print axioms TQ15Price.fixedBetter
#print axioms TQ15Price.near
#print axioms TQ15Price.feeBound
#print axioms TQ15Price.reserve
