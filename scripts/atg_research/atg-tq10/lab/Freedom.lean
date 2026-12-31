import Std
namespace TQ10State
abbrev S := Bool × Bool
def step (s : S) (p : Bool) : S := (xor s.2 p,s.1)
def run (s : S) (v : List Bool) := v.foldl step s
def check (v : List Bool) := v.foldl xor false
def parity (s : S) := xor s.1 s.2
theorem read (s : S) (p : Bool) :
    parity (step s p)=xor (parity s) p := by
  rcases s with ⟨a,b⟩
  cases a <;> cases b <;> cases p <;> rfl
theorem extend (s : S) (l : List Bool) :
    parity (run s l)=l.foldl xor (parity s) := by
  induction l generalizing s with
  | nil => rfl
  | cons p l ih =>
    change parity (run (step s p) l)=l.foldl xor (xor (parity s) p)
    rw [ih,read]
theorem total (l : List Bool) : parity (run (false,false) l)=check l := extend _ _
theorem two_place (u v a b : Bool) :
    step (step (u,v) a) b = (xor u b,xor v a) := rfl
theorem pair_decides (s : S) (a b c d : Bool) :
    (step (step s a) b=step (step s c) d) ↔ (a=c ∧ b=d) := by
  rcases s with ⟨u,v⟩
  cases u <;> cases v <;> cases a <;> cases b <;> cases c <;> cases d <;> decide
theorem zeroes (s : S) (k : Nat) : run s (List.replicate (2*k) false)=s := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [show 2*(k+1)=2*k+1+1 by omega,List.replicate_succ,List.replicate_succ]
    have e : step (step s false) false=s := by
      rcases s with ⟨a,b⟩;cases a <;> cases b <;> rfl
    change run (step (step s false) false) _=s
    rw [e,ih]
def slot (s : S) (a u b : Bool) := step (step (step s a) u) b
theorem stripe (s : S) (a u b : Bool) :
    slot s a u b=slot s (!a) u (!b) ∧ xor a u ≠ xor (!a) u := by
  rcases s with ⟨x,y⟩
  cases x <;> cases y <;> cases a <;> cases u <;> cases b <;> decide

-- Minimum compensation cost through either factor. Prices can have offsets.
def even (a b c d : Int) := min (a+c) (b+d)
def odd (a b c d : Int) := min (a+d) (b+c)
theorem compensate (a b c d : Int) (h : a≤b) (i : c≤d) :
    odd a b c d - even a b c d = min (b-a) (d-c) := by
  unfold even odd;omega
theorem associative (a b c d e f : Int) :
    (even (even a b c d) (odd a b c d) e f,
     odd (even a b c d) (odd a b c d) e f)=
    (even a b (even c d e f) (odd c d e f),
     odd a b (even c d e f) (odd c d e f)) := by
  unfold even odd; apply Prod.ext <;> simp only <;> omega
theorem coupled (a b c d : Int) : min a b+min c d ≤ min (a+c) (b+d) := by omega
theorem incompatible : min (0:Int) 4+min 4 0 < min (0+4) (4+0) := by decide
theorem input_independent (s t : S) (h : s=t) (l : List Bool) :
    run s l=run t l := by rw [h]
theorem parity_of_rem (k n : Nat) : (k+2*n)%2=k%2 := by omega
end TQ10State
#print axioms TQ10State.read
#print axioms TQ10State.extend
#print axioms TQ10State.total
#print axioms TQ10State.two_place
#print axioms TQ10State.pair_decides
#print axioms TQ10State.zeroes
#print axioms TQ10State.stripe
#print axioms TQ10State.compensate
#print axioms TQ10State.associative
#print axioms TQ10State.coupled
#print axioms TQ10State.incompatible
#print axioms TQ10State.input_independent
#print axioms TQ10State.parity_of_rem
