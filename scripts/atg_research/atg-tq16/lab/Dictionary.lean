import Std
namespace TQ16Book
-- For an arbitrary list of observed events and all candidate actions.
def total {α:Type} (l:List α) (f:α → Int) := (l.map f).sum
theorem plus {α:Type} (l:List α) (f g:α → Int) :
 total l (fun x => f x + g x) = total l f+total l g := by
 induction l with
 | nil => rfl
 | cons a l ih => simp [total] at *; omega
theorem mono {α:Type} (l:List α) (f g:α → Int) (p:∀x,f x≤g x) :
 total l f≤total l g := by
 induction l with
 | nil => simp [total]
 | cons a l ih => simp [total] at *;have h:=p a;omega
theorem zeros {α:Type} (l:List α) : (l.map (fun _ => (0:Int))).sum=0 := by
 induction l with
 | nil => rfl
 | cons a l ih => simp [ih]
theorem constantSum {α:Type} (l:List α) (v:Int) :
 total l (fun _ => v)=(l.length:Int)*v := by
 induction l with
 | nil => simp [total]
 | cons a l ih => simp [total] at ih ⊢;grind
theorem flatten {α β:Type} (l:List α) (m:List β) (f:α → β → Int) :
 total l (fun a => total m (f a))=total m (fun b => total l (fun a => f a b)) := by
 induction l with
 | nil => simp [total,zeros]
 | cons a l ih =>
   have e:=plus m (f a) (fun b => total l (fun x => f x b))
   simp [total] at *; omega
def high {β:Type} (m:List β) (f:β → Int) := (m.map f).foldr max 0
theorem cap {β:Type} (m:List β) (f:β → Int) (t:Int) (p:0≤t) :
 high m f ≤ t + total m (fun b => max 0 (f b-t)) := by
 induction m with
 | nil => simpa [high,total]
 | cons a l ih =>
   have k:=mono l (fun _ => (0:Int)) (fun b => max 0 (f b-t)) (by intro;omega)
   simp [high,total,zeros] at *
   omega
theorem certificate {α β:Type} (l:List α) (m:List β) (f:α → β → Int)
 (t:α → Int) (p:∀x,0≤t x) :
 total l (fun a => high m (f a)) ≤
 total l t + total m (fun b => total l (fun a => max 0 (f a b-t a))) := by
 have h:=mono l (fun a => high m (f a))
   (fun a => t a + total m (fun b => max 0 (f a b-t a))) (fun a => cap m (f a) (t a) (p a))
 rw [plus,flatten l m (fun a b => max 0 (f a b-t a))] at h
 exact h
theorem top {β:Type} (col:β → Int) (m:List β) (k threshold:Int)
 (len:(m.length:Int)=k) :
 total m col ≤ k*threshold + total m (fun b => max 0 (col b-threshold)) := by
 have h:=mono m col (fun b => threshold+max 0 (col b-threshold)) (by intro;omega)
 rw [plus] at h
 rw [constantSum,len] at h;exact h
theorem separable (a b c d u v w x:Int) (ha:a≤u) (hb:b≤v) (hc:c≤w) (hd:d≤x) :
 a+b+c+d≤u+v+w+x := by omega
theorem diminishing (x y v:Int) (h:x≤y) : max x v-x≥max y v-y := by omega
end TQ16Book
#print axioms TQ16Book.plus
#print axioms TQ16Book.mono
#print axioms TQ16Book.zeros
#print axioms TQ16Book.constantSum
#print axioms TQ16Book.flatten
#print axioms TQ16Book.cap
#print axioms TQ16Book.certificate
#print axioms TQ16Book.top
#print axioms TQ16Book.separable
#print axioms TQ16Book.diminishing
