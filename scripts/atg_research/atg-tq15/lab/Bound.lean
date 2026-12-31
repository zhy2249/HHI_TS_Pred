import Std
namespace TQ15Bound
theorem score (x a:Int) : x*x-(x-a)*(x-a)=2*x*a-a*a := by grind
theorem signCost (y e:Int) : (e+2*y)*(e+2*y)-e*e=4*y*(y+e) := by grind
theorem swap (z e:Int) : (e-z)*(e-z)-(e+z)*(e+z)= -4*z*e := by grind
def best {α:Type} (f:α → Int) (x:α) := ∀y, f y≤f x
theorem common {α:Type} (f a h:α → Int) (x y:α)
 (p:best (fun t => f t+h t) x)
 (q:best (fun t => f t+a t+h t) y) :
 a x ≤ f y+a y+h y-(f x+h x) ∧ f y+a y+h y-(f x+h x)≤a y := by
 have j:=p y;have k:=q x
 change f y+h y≤f x+h x at j
 change f x+a x+h x≤f y+a y+h y at k
 omega
theorem paidFlip (a d:Int) :
 min 0 a ≤ max 0 (a-d) - max 0 (-d) ∧ max 0 (a-d)-max 0 (-d)≤max 0 a := by omega
theorem locked (a d H h:Int) (p:a+H≤d) (q:H≤d) (bound:h≤H) :
 max 0 (a-d+h)-max 0 (h-d)=0 := by omega
theorem sandwich (o n u v x y L H:Int) (ox:o+L≤u) (oy:u≤o+H)
 (nx:n+L≤v) (ny:v≤n+H) (a:x=max 0 u) (b:y=max 0 v) :
 max 0 (n+L)-max 0 (o+H)≤y-x ∧ y-x≤max 0 (n+H)-max 0 (o+L) := by
 omega
-- Largest nonempty additive subset. If any positive entry exists, drop negatives.
def allPos (s:List Int) := (s.map (fun x => max 0 x)).sum
theorem contains (s:List Int) : 0≤allPos s := by
 induction s with
 | nil => simp [allPos]
 | cons a l ih => simp [allPos] at ih ⊢;omega
theorem subset (s:List Int) (sel:Int → Bool) :
 (s.filter sel).sum ≤ allPos s := by
 induction s with
 | nil => simp [allPos]
 | cons a l ih =>
   rw [List.filter_cons]
   simp [allPos] at ih ⊢
   split <;> (try simp) <;> omega
theorem achieve (s:List Int) :
 (s.filter (fun n => decide (0<n))).sum=allPos s := by
 induction s with
 | nil => simp [allPos]
 | cons a l ih =>
   rw [List.filter_cons];split <;> simp [List.sum_cons,ih,allPos] at * <;> omega
end TQ15Bound
#print axioms TQ15Bound.score
#print axioms TQ15Bound.signCost
#print axioms TQ15Bound.swap
#print axioms TQ15Bound.common
#print axioms TQ15Bound.paidFlip
#print axioms TQ15Bound.locked
#print axioms TQ15Bound.sandwich
#print axioms TQ15Bound.contains
#print axioms TQ15Bound.subset
#print axioms TQ15Bound.achieve
