import Std
namespace TQ13Quotient
abbrev S := Bool × Bool × Bool
def T (s:S) (p h:Bool) : S := (s.2.1 ^^ p,s.1,s.2.2 ^^ h)
def z (s:S) := T s false false
def one (s:S) := T s true false
def on (s:S) := !s.2.1 || s.2.2
def r (s:S) : Nat := if on s then (if s.1 then 6 else 7) else 8

-- Every state occurs from a positive leading digit, even after padding with zero pairs.
theorem reachable (s:S) : ∃ p h q:Bool, T (T (false,false,false) p h) q false=s := by
 rcases s with ⟨a,b,c⟩
 exact ⟨b,c,a,by cases a<;>cases b<;>cases c<;>rfl⟩
theorem branches (s:S) : r s=8 ∨ r s=6 ∨ r s=7 := by unfold r;grind
theorem observeTwo (a b c:Bool) : (z (a,b,c)).1=b := by cases b <;>rfl
theorem afterZeros (a b c:Bool) : on (z (z (a,b,c)))=(!b || c) := by cases b<;>cases c<;>rfl
theorem afterOne (a b c:Bool) : on (z (one (a,b,c)))=(b || c) := by cases b<;>cases c<;>rfl
theorem decode_carry (s:S) :
    (on (z (z s)) && on (z (one s)))=s.2.2 := by
 rcases s with ⟨a,b,c⟩;rw [afterZeros,afterOne];cases b<;>cases c<;>rfl
def witness2 (s:S) := (s.1,(z s).1,on (z (z s)),on (z (one s)))
theorem injective_two (s t:S) (h:witness2 s=witness2 t) : s=t := by
 have a:=(congrArg (fun x => x.1) h)
 have b:=(congrArg (fun x => x.2.1) h)
 have c:=(congrArg (fun x => x.2.2.1 && x.2.2.2) h)
 change (on (z (z s)) && on (z (one s)))=(on (z (z t)) && on (z (one t))) at c
 rw [decode_carry,decode_carry] at c
 rcases s with ⟨s1,s2,s3⟩;rcases t with ⟨t1,t2,t3⟩
 change (z (s1,s2,s3)).1=(z (t1,t2,t3)).1 at b
 rw [observeTwo,observeTwo] at b
 exact Prod.ext a (Prod.ext b c)
theorem lower {A:Type} (f:S→A) (g:A→Bool×Bool×Bool×Bool)
 (ok:∀s, g (f s)=witness2 s) (s t:S) (same:f s=f t) : s=t := by
 apply injective_two;rw [←ok s,←ok t,same]

-- At one position left only the pair (s.1, s.2.1) and a conditional carry matter.
def slim (s:S) : S := (s.1,s.2.1,s.1 && s.2.2)
def readOne (s:S) (p h:Bool) := (s.1,s.2.1,r (T s p h))
theorem slim_ok (s:S) (p h:Bool) : readOne (slim s) p h=readOne s p h := by
 rcases s with ⟨a,b,c⟩;cases a <;>rfl
theorem idem (s:S) : slim (slim s)=slim s := by
 rcases s with ⟨a,b,c⟩;cases a <;>rfl
theorem separate (s:S) : (decide (r (z s)≠8) && s.1)=(slim s).2.2 := by
 rcases s with ⟨a,b,c⟩;cases a<;>cases b<;>cases c<;>rfl
theorem exact_six (s t:S) : slim s=slim t ↔ ∀ p h, readOne s p h=readOne t p h := by
 constructor
 · intro e p h;rw [← slim_ok s,← slim_ok t,e]
 · intro e
   have j:=e false false
   have j0:(s.1,s.2.1,r (z s))=(t.1,t.2.1,r (z t)):=j
   simp only [Prod.mk.injEq] at j0
   have k:=(separate s).symm
   rw [j0.2.2,j0.1,separate t] at k
   exact Prod.ext j0.1 (Prod.ext j0.2.1 k)

def cases8 : List S := [ (false,false,false),(true,false,false),(false,true,false),(true,true,false),
 (false,false,true),(true,false,true),(false,true,true),(true,true,true)]
theorem countSix : (cases8.map slim).eraseDups.length=6 := by decide
theorem countThree : (cases8.map r).eraseDups.length=3 := by decide
theorem collision : (z (false,true,false)).1=(z (false,true,true)).1 ∧
  r (false,true,false)≠r (false,true,true) := by decide
end TQ13Quotient
#print axioms TQ13Quotient.reachable
#print axioms TQ13Quotient.branches
#print axioms TQ13Quotient.observeTwo
#print axioms TQ13Quotient.afterZeros
#print axioms TQ13Quotient.afterOne
#print axioms TQ13Quotient.decode_carry
#print axioms TQ13Quotient.injective_two
#print axioms TQ13Quotient.lower
#print axioms TQ13Quotient.slim_ok
#print axioms TQ13Quotient.idem
#print axioms TQ13Quotient.separate
#print axioms TQ13Quotient.exact_six
#print axioms TQ13Quotient.countSix
#print axioms TQ13Quotient.countThree
#print axioms TQ13Quotient.collision
