import Std
namespace TQ17Receipt
abbrev Q := Bool × Bool
def zero : Q := (false,false)
def plus (a b:Q) : Q := (a.1 ^^ b.1,a.2 ^^ b.2)
def turn (p:Q) : Q := (p.2,p.1)
def fuse (I:Bool) (s h:Q) := if I then plus h s else turn h
theorem self (a:Q) : plus a a=zero := by simp [plus,zero]
theorem involution (I:Bool) (s h:Q) : fuse I s (fuse I s h)=h := by
 cases I <;> simp [fuse,turn,plus]
theorem inject (I:Bool) (s x y:Q) (p:fuse I s x=fuse I s y) : x=y := by
 have a:=congrArg (fuse I s) p
 simpa [involution] using a
def step (s:Q) (p:Bool) : Q := (s.2 ^^ p,s.1)
theorem pair (s:Q) (a b:Bool) : step (step s a) b=(s.1 ^^ b,s.2 ^^ a) := by rfl
theorem merge (s:Q) (a b c:Bool) :
 step (step (step s a) b) c=step (step (step s (!a)) b) (!c) := by
 rcases s with ⟨s,t⟩;cases t <;> cases a <;> cases c <;> rfl
def col (j:Nat) : Q := if j%3=0 then (true,false) else if j%3=1 then (false,true) else (true,true)
def repair (j:Nat) := plus (col j) (col (j+2))
theorem period (j:Nat) : col (j+3)=col j := by
 have h:(j+3)%3=j%3:=by omega
 simp [col,h]
theorem twoApart (j:Nat) : repair j≠zero := by
 have t: (j%3=0 ∧ (j+2)%3=2) ∨ (j%3=1 ∧ (j+2)%3=0) ∨ (j%3=2 ∧ (j+2)%3=1) := by omega
 rcases t with ⟨a,b⟩|⟨a,b⟩|⟨a,b⟩ <;> simp [repair,col,a,b,plus,zero]
theorem span (q:Q) (k:q≠zero) : repair 0=q ∨ repair 1=q ∨ repair 2=q := by
 rcases q with ⟨a,b⟩
 cases a <;> cases b <;> first | decide | exact False.elim (k rfl)
def base (t:Nat) := if t<4 then t else t-2
def suffix (t:Nat) := decide (t≥4)
def read (size c:Nat) (r:Bool) := if size=6 ∧ c≥2 ∧ r=true then c+2 else c
theorem unique (size t:Nat) (a:size=4 ∨ size=6) (b:t<size) :
 base t<4 ∧ read size (base t) (suffix t)=t := by
 unfold base read suffix; simp only [decide_eq_true_eq];grind
theorem valid (size c:Nat) (a:size=4 ∨ size=6) (b:c<4) (r:Bool) :
 read size c r<size ∧ base (read size c r)=c := by
 unfold base read;grind
theorem sufficient (K U:Nat) (h:7≤K) (hu:K≤U) : 6<U := by omega
def len (size c:Nat) : Nat := if size=6 ∧ c≥2 then 1 else 0
theorem funding (size t:Nat) (a:size=4 ∨ size=6) (b:t<size) :
 (if size=6 ∧ t≥2 then 3 else 2)=len size (base t)+2 := by
 unfold len base;grind
end TQ17Receipt
#print axioms TQ17Receipt.self
#print axioms TQ17Receipt.involution
#print axioms TQ17Receipt.inject
#print axioms TQ17Receipt.pair
#print axioms TQ17Receipt.merge
#print axioms TQ17Receipt.period
#print axioms TQ17Receipt.twoApart
#print axioms TQ17Receipt.span
#print axioms TQ17Receipt.unique
#print axioms TQ17Receipt.valid
#print axioms TQ17Receipt.sufficient
#print axioms TQ17Receipt.funding
