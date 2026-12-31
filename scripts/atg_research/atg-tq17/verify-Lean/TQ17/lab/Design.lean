import Std
namespace TQ17Design
def low {α:Type} (c:α → Int) (x:α) := ∀y,c x≤c y
def high {α:Type} (c:α → Int) (x:α) := ∀y,c y≤c x
-- Cost of one core address if it can be read, composed with the DQ substitution geometry.
theorem joint {α β:Type} (c:α → β → Int) (path:α → β) (r:α)
 (e:∀a,low (c a) (path a)) (g:low (fun a=>c a (path a)) r) :
 ∀a b,c r (path r)≤c a b := by
 intro a b;exact Int.le_trans (g a) (e a b)
theorem complement (d a:Int) : d-min d a=max 0 (d-a) := by omega
theorem conserve (b c d:Int) : min b (min c d)=min (min b c) d := by omega
theorem selection (d a b:Int) : d-min d (min a b)=max (max 0 (d-a)) (max 0 (d-b)) := by omega
theorem regret (a b c:Int) (h:a≤b) : a-min b c=max 0 (a-c)-min (b-a) (max 0 (c-a)) := by omega
theorem lowerFuture (x y r t e:Int) (p:x≤y) (q:r-t≤e) : x+r≤y+t+e := by omega
theorem stable (x y r s d:Int) (p:-d≤r) (q:r≤d) (a:-d≤s) (b:s≤d) :
 x-y-2*d≤x+r-(y+s) ∧ x+r-(y+s)≤x-y+2*d := by omega
def tot {α:Type} (l:List α) (f:α → Int) := (l.map f).sum
theorem monotone {α:Type} (l:List α) (f g:α → Int) (h:∀a,f a≤g a) :
 tot l f≤tot l g := by
 induction l with
 | nil => simp [tot]
 | cons u l ih => simp [tot] at ih ⊢;have k:=h u;omega
theorem universal {α β:Type} (l:List α) (gain:α → β → Int) (joint:β)
 (free:α → β) (h:∀a,high (gain a) (free a)) :
 tot l (fun a=>gain a joint)≤tot l (fun a=>gain a (free a)) := by
 exact monotone l _ _ fun a=>h a joint
theorem sandwich {α:Type} (l:List α) (low0 one high0:α → Int)
 (h:∀a,low0 a≤one a) (g:∀a,one a≤high0 a) :
 tot l low0≤tot l one ∧ tot l one≤tot l high0 :=
 ⟨monotone l _ _ h,monotone l _ _ g⟩
theorem rateBudget (s target change overhead:Int) (q:0≤overhead) :
 (target≤s-overhead-change ↔ change+overhead≤s-target) ∧
 s-overhead-change≤s-change := by omega
end TQ17Design
#print axioms TQ17Design.joint
#print axioms TQ17Design.complement
#print axioms TQ17Design.conserve
#print axioms TQ17Design.selection
#print axioms TQ17Design.regret
#print axioms TQ17Design.lowerFuture
#print axioms TQ17Design.stable
#print axioms TQ17Design.monotone
#print axioms TQ17Design.universal
#print axioms TQ17Design.sandwich
#print axioms TQ17Design.rateBudget
