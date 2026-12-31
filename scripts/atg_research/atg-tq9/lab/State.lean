import Std
namespace TQ9
/-- Low phase, hidden phase. -/
abbrev S := Bool × Bool
def move (s : S) (p : Bool) : S := (xor s.2 p, s.1)
def path (s : S) (l : List Bool) := l.foldl move s
def flag (s : S) : Bool × Bool := (s.1, s.1 && s.2)
def rice (s : S) (k : Nat) := (1+s.1.toNat)*2^k
def atOne (s : S) (p : Bool) := flag (move s p)
def flip (s : S) (p : Bool) : S :=
  let v := move s p
  (v.1, xor v.2 (p && !v.1))
def absorb (_ : S) (_ : Bool) : Unit := ()
theorem event_injective (s t : S) (p : Bool) (h : move s p = move t p) : s = t := by
  rcases s with ⟨a,b⟩
  rcases t with ⟨c,d⟩
  cases a <;> cases b <;> cases c <;> cases d <;> cases p <;> simp_all [move]
theorem two_readouts (s : S) : (s.1,(move s false).1)=s := by
  rcases s with ⟨a,b⟩
  cases b <;> rfl
theorem minimal_interior {α : Type} (q : S → α) (f g : α → Bool)
    (a : ∀ s, f (q s) = s.1) (b : ∀ s, g (q s) = (move s false).1)
    (s t : S) (h : q s = q t) : s=t := by
  calc s = (f (q s),g (q s)) := by rw [a,b,two_readouts]
       _ = (f (q t),g (q t)) := by rw [h]
       _ = t := by rw [a,b,two_readouts]
theorem pairzero (s : S) : move (move s false) false=s := by
  rcases s with ⟨a,b⟩
  cases a <;> cases b <;> rfl
theorem skip (s : S) (k : Nat) : path s (List.replicate (2*k) false)=s := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [show 2*(k+1)=2*k+1+1 by omega, List.replicate_succ, List.replicate_succ]
    change path (move (move s false) false) _ = s
    rw [pairzero,ih]
theorem skip_group (s : S) : path s (List.replicate 16 false)=s := skip s 8
theorem terminal_quotient (s t : S) :
    flag s=flag t ↔ (s.1=t.1 ∧ (s.1=true → s.2=t.2)) := by
  rcases s with ⟨a,b⟩
  rcases t with ⟨c,d⟩
  cases a <;> cases b <;> cases c <;> cases d <;> decide
theorem projection (s : S) : flag (flag s)=flag s := by
  rcases s with ⟨a,b⟩
  cases a <;> cases b <;> rfl
theorem canonical_readout (s : S) (p : Bool) (k : Nat) :
    (atOne s p).1=(move s p).1 ∧ flag (atOne s p)=flag (move s p) ∧
    rice (atOne s p) k = rice (move s p) k := ⟨rfl,projection _,rfl⟩
theorem terminal_min {α : Type} (q : S → α) (f : α → S)
    (h : ∀ s, f (q s) = flag s) (s t : S) (e : q s=q t) : flag s=flag t := by
  rw [← h,← h,e]
theorem three_needed : flag (false,false) ≠ flag (true,false) ∧
    flag (true,false) ≠ flag (true,true) ∧ flag (true,true) ≠ flag (false,false) := by decide
theorem not_earlier : flag (false,false)=flag (false,true) ∧
  (move (false,false) false).1 ≠ (move (false,true) false).1 := by decide
theorem spare_route (s : S) (p : Bool) :
    flag (flip s p)=flag (move s p) := by
  rcases s with ⟨a,b⟩
  cases a <;> cases b <;> cases p <;> decide
theorem route_changes : flip (false,true) true ≠ move (false,true) true := by decide
theorem last_merge (s t : S) (p r : Bool) : absorb s p = absorb t r := rfl
end TQ9
#print axioms TQ9.event_injective
#print axioms TQ9.two_readouts
#print axioms TQ9.minimal_interior
#print axioms TQ9.pairzero
#print axioms TQ9.skip
#print axioms TQ9.skip_group
#print axioms TQ9.terminal_quotient
#print axioms TQ9.projection
#print axioms TQ9.canonical_readout
#print axioms TQ9.terminal_min
#print axioms TQ9.three_needed
#print axioms TQ9.not_earlier
#print axioms TQ9.spare_route
#print axioms TQ9.route_changes
#print axioms TQ9.last_merge
