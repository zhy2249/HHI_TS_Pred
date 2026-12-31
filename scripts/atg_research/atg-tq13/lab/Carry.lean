import Std
namespace TQ13Carry

abbrev S := Bool × Bool × Bool
def init : S := (false,false,false)
def p (m:Nat) := decide (m%2=1)
def h (m:Nat) := decide (m/2%2=1)
def step (s:S) (m:Nat) : S :=
 (s.2.1 ^^ p m, s.1, s.2.2 ^^ h m)
def old (s:Bool × Bool) (m:Nat) := (s.2 ^^ p m,s.1)
def drop (s:S) : Bool × Bool := (s.1,s.2.1)
def walk (s:S) (q:List Nat) := q.foldl step s
def hx (q:List Nat) := q.foldr (fun m d => h m ^^ d) false
def agg (q:List Nat) := (q.map (fun m => m/2)).sum
theorem bitLaw (m:Nat) : h m=decide (2≤m%4) := by
  unfold h;apply Bool.eq_iff_iff.mpr; simp only [decide_eq_true_eq];omega
theorem parity_sum (a b:Nat) : p (a+b)=(p a ^^ p b) := by
  unfold p
  by_cases e:a%2=1 <;>by_cases f:b%2=1 <;>
    simp [e,f] <;> omega
theorem parity_square (m:Nat) :
   h m = p (m*(m-1)/2) := by
  rw [bitLaw]
  unfold p
  cases m with
  | zero => rfl
  | succ n =>
   simp only [Nat.add_sub_cancel]
   have u : (n+1)*n%4=(n%4+1)*(n%4)%4 := by
     rw [Nat.mul_mod (n+1),Nat.add_mod n,show 1%4=1 by decide]
     rw [Nat.mul_mod (n%4+1) (n%4),Nat.mod_mod]
   have v:n%4=0 ∨ n%4=1 ∨ n%4=2 ∨ n%4=3 := by omega
   apply Bool.eq_iff_iff.mpr
   simp only [decide_eq_true_eq]
   rcases v with f|f|f|f <;> rw [f] at u <;> simp only [Nat.reduceAdd,Nat.reduceMul,Nat.reduceMod] at u <;>omega
theorem square_identity (q:List Nat) : hx q=p ((q.map (fun m => m*(m-1)/2)).sum) := by
 induction q with
 | nil => rfl
 | cons m xs ih =>
   simp only [List.map_cons,List.sum_cons,parity_sum]
   change (h m ^^ hx xs)=_
   rw [parity_square,ih]
theorem aggregate (q:List Nat) : hx q=p (agg q) := by
 induction q with
 | nil => rfl
 | cons m xs ih =>
   rw [show agg (m::xs)=m/2+agg xs by simp [agg],parity_sum]
   change (h m ^^ hx xs)=_
   rw [ih];rfl
theorem projects (s:S) (m:Nat) : drop (step s m)=old (drop s) m := rfl
theorem projectsAll (s:S) (q:List Nat) : drop (walk s q)=q.foldl old (drop s) := by
 induction q generalizing s with
 | nil => rfl
 | cons m xs ih => exact ih (step s m)
theorem carry (s:S) (q:List Nat) : (walk s q).2.2=(s.2.2 ^^ hx q) := by
 induction q generalizing s with
 | nil => simp [walk,hx]
 | cons m xs ih =>
   change (walk (step s m) xs).2.2=(s.2.2 ^^ (h m ^^ hx xs))
   rw [ih];exact Bool.xor_assoc _ _ _
theorem join (s:S) (q r:List Nat) : walk s (q++r)=walk (walk s q) r := by simp [walk]
theorem compose (q r:List Nat) : hx (q++r)=(hx q ^^ hx r) := by
 induction q with
 | nil => simp [hx]
 | cons m xs ih =>
   rw [List.cons_append]
   change (h m ^^ hx (xs++r))=((h m ^^ hx xs) ^^ hx r)
   rw [ih,Bool.xor_assoc]
theorem cancel (s:S) : step (step s 0) 0=s := by
  rcases s with ⟨a,b,c⟩;cases a<;>cases b<;>cases c<;>rfl
theorem zeroes (s:S) (k:Nat) : walk s (List.replicate (2*k) 0)=s := by
 induction k with
 | zero => rfl
 | succ k ih =>
   rw [show 2*(k+1)=2*k+1+1 by omega,List.replicate_succ,List.replicate_succ]
   change walk (step (step s 0) 0) _=s
   rw [cancel,ih]
theorem cg (s:S) : walk s (List.replicate 16 0)=s := zeroes s 8
theorem tu_reset (xs ys:List Nat) :
  ((walk init xs,walk init ys)).2=walk init ys := rfl
theorem bits_example : walk init [2,0] = (false,false,true) := by decide
end TQ13Carry
#print axioms TQ13Carry.bitLaw
#print axioms TQ13Carry.parity_sum
#print axioms TQ13Carry.parity_square
#print axioms TQ13Carry.square_identity
#print axioms TQ13Carry.aggregate
#print axioms TQ13Carry.projects
#print axioms TQ13Carry.projectsAll
#print axioms TQ13Carry.carry
#print axioms TQ13Carry.join
#print axioms TQ13Carry.compose
#print axioms TQ13Carry.cancel
#print axioms TQ13Carry.zeroes
#print axioms TQ13Carry.cg
#print axioms TQ13Carry.tu_reset
#print axioms TQ13Carry.bits_example
