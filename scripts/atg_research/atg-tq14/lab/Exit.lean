import Std
namespace TQ14Exit
abbrev S := Bool × Bool
def T (s:S) (p:Bool) : S := (s.2 ^^ p,s.1)
def swap (s:S) : S := (s.2,s.1)
def plus (x y:S) : S := (x.1 ^^ y.1,x.2 ^^ y.2)
def start : S := (false,false)
def walk (s:S) (l:List Bool) := l.foldl T s
def combine (s:S) (n:Nat) : S := Nat.rec (motive:=fun _=> S) s (fun _ v => swap v) n
def answer (l:List Bool) := walk start l
theorem merge (s:S) (u v:List Bool) :
 walk s (u++v) = walk (walk s u) v := by simp [walk]
theorem push (x y:S) (p:Bool) : T (plus x y) p=plus (T x p) (swap y) := by
 rcases x with ⟨a,b⟩;rcases y with ⟨c,d⟩
 cases b<;>cases d<;>cases p<;>rfl
theorem consSwap (s:S) (n:Nat) : combine (swap s) n=combine s (n+1) := by
 induction n with
 | zero => rfl
 | succ n ih => exact congrArg swap ih
theorem forward (q:List Bool) (x y:S) :
 walk (plus x y) q=plus (walk x q) (combine y q.length) := by
 induction q generalizing x y with
 | nil => rfl
 | cons p l ih =>
   change walk (T (plus x y) p) l=plus (walk (T x p) l) (combine y (l.length+1))
   rw [push,ih,consSwap]
theorem representation (s:S) (q:List Bool) :
 walk s q=plus (answer q) (combine s q.length) := by
 have z:plus start s=s:=by rcases s with ⟨a,b⟩;cases a<;>cases b<;>rfl
 have w:=forward q start s;rw [z] at w;exact w
theorem cancel (s x y:S) : plus x s=plus y s ↔ x=y := by
 constructor
 · intro h
   have t (v:S):plus (plus v s) s=v:=by simp [plus]
   have a:=congrArg (fun z => plus z s) h
   rw [t,t] at a;exact a
 · intro e;rw [e]
theorem iff_answer (s:S) (q r:List Bool) (len:q.length=r.length) :
 walk s q=walk s r ↔ answer q=answer r := by
 rw [representation,representation s r,len,cancel]
theorem pair (s:S) (p q:Bool) : T (T s p) q=(s.1 ^^ q,s.2 ^^ p) := rfl
theorem doubleZero (s:S) : T (T s false) false=s := by simp [T]
theorem pad (s:S) (k:Nat) : walk s (List.replicate (2*k) false)=s := by
 induction k with
 | zero => rfl
 | succ k ih =>
   rw [show 2*(k+1)=2*k+1+1 by omega,List.replicate_succ,List.replicate_succ]
   change walk (T (T s false) false) _=s
   rw [doubleZero,ih]
theorem skip16 (s:S) : walk s (List.replicate 16 false)=s := pad s 8
theorem arbitrary_continuation (s:S) (a b z:List Bool) (e:walk s a=walk s b) :
 walk s (a++z)=walk s (b++z) := by rw [merge,merge s b,e]
theorem rightCancel (s t:S) (q:List Bool) (e:walk s q=walk t q) : s=t := by
 induction q generalizing s t with
 | nil => exact e
 | cons a l ih =>
   have g:T s a=T t a:=ih (T s a) (T t a) e
   rcases s with ⟨x,y⟩;rcases t with ⟨z,w⟩;cases a<;>simp [T] at g ⊢ <;>grind
theorem four (s:S) (p q r t:Bool) :
  walk s [p,q,r,t] = (s.1 ^^ (q ^^ t),s.2 ^^ (p ^^ r)) := by
  change ((s.1 ^^ q) ^^ t,(s.2 ^^ p) ^^ r)=_
  rw [Bool.xor_assoc,Bool.xor_assoc]
theorem four_eq (s:S) (p q r t a b c d:Bool) :
 walk s [p,q,r,t]=walk s [a,b,c,d] ↔ (q ^^ t)=(b ^^ d) ∧ (p ^^ r)=(a ^^ c) := by
 rw [iff_answer s [p,q,r,t] [a,b,c,d] rfl];simp [answer,four,start]
theorem four_join (s t:S) (p q:Bool) :
 walk s [p,q,(p ^^ s.2 ^^ t.2),(q ^^ s.1 ^^ t.1)]=t := by
 rw [four];simp
theorem four_only (s t:S) (p q r u:Bool) (h:walk s [p,q,r,u]=t) :
 r=(p ^^ s.2 ^^ t.2) ∧ u=(q ^^ s.1 ^^ t.1) := by
 rw [four] at h
 subst t
 simp
theorem move (s:S) (x y:Bool) : walk s [x,y,false]=walk s [false,y,x] := by
 simp [walk,T]
theorem insert (s:S) (p:Bool) : walk s [true,p,true]=walk s [false,p,false] := by
 simp [walk,T]
theorem inner (s:S) : (T s true).1 ≠ (T s false).1 := by
 simp [T]
end TQ14Exit
#print axioms TQ14Exit.merge
#print axioms TQ14Exit.push
#print axioms TQ14Exit.consSwap
#print axioms TQ14Exit.forward
#print axioms TQ14Exit.representation
#print axioms TQ14Exit.cancel
#print axioms TQ14Exit.iff_answer
#print axioms TQ14Exit.pair
#print axioms TQ14Exit.doubleZero
#print axioms TQ14Exit.pad
#print axioms TQ14Exit.skip16
#print axioms TQ14Exit.arbitrary_continuation
#print axioms TQ14Exit.rightCancel
#print axioms TQ14Exit.four
#print axioms TQ14Exit.four_eq
#print axioms TQ14Exit.four_join
#print axioms TQ14Exit.four_only
#print axioms TQ14Exit.move
#print axioms TQ14Exit.insert
#print axioms TQ14Exit.inner
