import Std
namespace TQ13Certificate

-- Any integer upper envelope satisfying the per-class charge condition gives a valid global bound.
def total {A:Type} (l:List A) (f:A→Int) := (l.map f).sum
theorem add {A:Type} (l:List A) (f g:A→Int) :
 total l (fun x=> f x+g x)=total l f+total l g := by
 induction l with
 | nil => simp [total]
 | cons a l ih =>
   simp only [total,List.map_cons,List.sum_cons] at *
   omega
theorem mono {A:Type} (l:List A) (f g:A→Int) (h:∀ x∈l, f x≤g x) :
 total l f≤total l g := by
 induction l with
 | nil => simp [total]
 | cons a l ih =>
   have q:=h a (by simp)
   have t:=ih (fun x y => h x (by simp [y]))
   simp only [total,List.map_cons,List.sum_cons] at *
   omega
theorem nonneg {A:Type} (l:List A) (f:A→Int) (pos:∀x, 0≤f x) :
  0≤total l f := by
 induction l with
 | nil => simp [total]
 | cons a l ih =>
   have t:=pos a; simp only [total,List.map_cons,List.sum_cons] at *;omega
theorem single {A:Type} (l:List A) (f:A→Int) (pos:∀x,0≤f x)
 (z:A) (h:z∈l) : f z ≤total l f := by
 induction l with
 | nil => simp at h
 | cons a l ih =>
   have p:=pos a; have sem:=nonneg l f pos
   simp only [List.mem_cons] at h
   change f z ≤ f a+total l f
   rcases h with rfl | b
   · omega
   · have g:=ih b;omega
theorem transpose {A B:Type} (l:List A) (m:List B) (f:A→B→Int) :
 total l (fun x=>total m (f x))=total m (fun y=>total l (fun x=>f x y)) := by
 induction l with
 | nil =>
   have g:total m (fun _ => (0:Int))=0 := by
     induction m with
     | nil => rfl
     | cons a ms h => simp [total] at *;exact h
   simpa [total] using g.symm
 | cons a l ih =>
   change total m (f a)+total l (fun x => total m (f x))=
       total m (fun y => f a y+total l (fun x => f x y))
   rw [ih,add m (f a) (fun y=>total l (fun x=> f x y))]

-- Row i can always count b i. A new answer can exceed it only by its own positive surplus.
theorem global {I T A:Type} (rows:List I) (tags:List T)
    (v:I→T→A→Int) (b:I→Int) (cap:T→Int)
    (rule:T→A) (pick:I→T) (ok:∀ i∈rows,pick i ∈ tags)
    (h:∀t∈tags,∀a,total rows (fun i=>max 0 (v i t a-b i))≤cap t) :
 total rows (fun i=>v i (pick i) (rule (pick i))) ≤ total rows b + total tags cap := by
 let e := fun i t => max 0 (v i t (rule t)-b i)
 have one : ∀i∈rows, v i (pick i) (rule (pick i)) ≤ b i+total tags (e i) := by
  intro i hi
  have c:=single tags (e i) (fun t => by unfold e;omega) (pick i) (ok i hi)
  unfold e at c ⊢;omega
 have t:=mono rows _ _ one
 rw [add rows b (fun i=>total tags (e i)),transpose rows tags e] at t
 have y:=mono tags (fun t=>total rows (fun i=>e i t)) cap (fun s hs=>h s hs (rule s))
 omega
theorem localBound (x y b:Int) :
 max x y≤b+max 0 (x-b)+max 0 (y-b) := by omega
theorem singleton (x b:Int) : max x b = b + max 0 (x-b) := by omega
theorem merge (c d tail:Int) (e:c≤d) : c+tail≤d+tail := by omega
theorem collision :
   (0:Int)<1 ∧ 0+2>1+0 := by decide
theorem erase (a b c d:Int) :
   (a-b)+(b-c)+(c-d)=a-d := by omega
theorem paid (b x y:Int) : b-min (x+1) (y+1)=max (b-x) (b-y)-1 := by omega
theorem capacity (x y:Int) : min x y ≤ x ∧ min x y ≤ y := by omega
end TQ13Certificate
#print axioms TQ13Certificate.add
#print axioms TQ13Certificate.mono
#print axioms TQ13Certificate.nonneg
#print axioms TQ13Certificate.single
#print axioms TQ13Certificate.transpose
#print axioms TQ13Certificate.global
#print axioms TQ13Certificate.localBound
#print axioms TQ13Certificate.singleton
#print axioms TQ13Certificate.merge
#print axioms TQ13Certificate.collision
#print axioms TQ13Certificate.erase
#print axioms TQ13Certificate.paid
#print axioms TQ13Certificate.capacity
