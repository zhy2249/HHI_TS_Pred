import Std
namespace TQ12Structure
abbrev State := Bool × Bool
def step (s : State) (p : Bool) : State := (s.2 ^^ p, s.1)
def run (s : State) (l : List Bool) : State := l.foldl step s
theorem two (a b u v : Bool) : step (step (a,b) u) v = (a ^^ v,b ^^ u) := rfl
theorem unchanged (s : State) : step (step s false) false=s := by
   rcases s with ⟨x,y⟩;cases x <;> cases y <;>decide
theorem skipZeros (s : State) (u:Nat) : run s (List.replicate (2*u) false)=s := by
 induction u with
 | zero => rfl
 | succ u ih =>
   rw [show 2*(u+1)=2*u+1+1 by omega,List.replicate_succ,List.replicate_succ]
   change run (step (step s false) false) _=s
   rw [unchanged,ih]
theorem skipGroup (s : State) : run s (List.replicate 16 false)=s := skipZeros s 8
theorem stateCancel (s t : State) (p : Bool) (h:step s p=step t p) : s=t := by
 rcases s with ⟨x,y⟩;rcases t with ⟨u,v⟩
 cases x <;>cases y <;>cases u <;>cases v <;>cases p <;>revert h <;>decide
theorem detect (s:State) : step s false≠step s true := by
  rcases s with ⟨x,y⟩;cases x <;>cases y <;>decide
theorem suffix (s t:State) (l:List Bool) (e:run s l=run t l) : s=t := by
 induction l generalizing s t with
 | nil => exact e
 | cons x xs ih => exact stateCancel s t x (ih (step s x) (step t x) e)
def tag (s:State) (K L:Nat) := s.1.toNat+2*s.2.toNat+4*(K%2)+8*(L%2)
theorem bounded (s:State) (K L:Nat) : tag s K L<16 := by
  rcases s with ⟨x,y⟩;cases x <;>cases y <;>simp [tag] <;>omega
theorem fields (s:State) (K L:Nat) :
  tag s K L % 4=s.1.toNat+2*s.2.toNat ∧
  tag s K L/4%2=K%2 ∧ tag s K L/8=L%2 := by
  rcases s with ⟨x,y⟩;cases x <;>cases y <;>simp [tag] <;>omega
theorem available (K h:Nat) (k:5≤K) (b:h≤4) : 0<K-h := by omega
theorem original (K h : Nat) (k:5≤K) (b:h≤4) : h+1+(K-h-1)=K := by omega
theorem scheduler (n t K:Nat) (e:t+1≥n) (k:5≤K) : decide (n≤t+1 ∧ 5≤K)=true := by simp [e,k]
theorem conflict_known (x y : Bool) (h:x≠y) : ¬∃ b : Bool, b=x ∧ b=y := by grind
theorem prefix_coincides {A : Type} (l : List A) (x : A) (p q : List A) :
    ((l++x::p)[l.length]?)=((l++x::q)[l.length]?) := by
  simp

def withZero (m z : Nat) := if m=0 then z else if m≤z then m-1 else m
def restore (u z : Nat) := if u=z then 0 else if u<z then u+1 else u
theorem raw_inverse (m z:Nat) : restore (withZero m z) z=m := by unfold restore withZero;grind
theorem raw_forward (u z:Nat) : withZero (restore u z) z=u := by unfold withZero restore;grind
theorem knownNZ (m:Nat) (h:0<m) : m-1+1=m := by omega
theorem improves (m z:Nat) (h:0<m) : m-1≤withZero m z := by unfold withZero;grind
theorem guard (m z:Nat) (g:withZero m z ≠ m-1) (h:0<m) : z<m := by unfold withZero at g;grind
theorem tail_inverse (m : Nat) (e:8≤m) :
  8+(m-8)%2+2*((m-8)/2)=m := by omega

def toggled (x r : Int) := (x+r)*(x+r)-(x-r)*(x-r)
theorem flip (a e:Int) : toggled (a+e) a=4*a*(a+e) := by unfold toggled;grind
theorem forcedMinimum (a b : Int) (ha:a≥0) (hb:b≥0) :
 min a b ≤ a+b := by omega
theorem parity_zero (a b : Bool) : (a ^^ b)=false ↔ a=b := by cases a <;>cases b <;>decide
end TQ12Structure
#print axioms TQ12Structure.two
#print axioms TQ12Structure.unchanged
#print axioms TQ12Structure.skipZeros
#print axioms TQ12Structure.skipGroup
#print axioms TQ12Structure.stateCancel
#print axioms TQ12Structure.detect
#print axioms TQ12Structure.suffix
#print axioms TQ12Structure.bounded
#print axioms TQ12Structure.fields
#print axioms TQ12Structure.available
#print axioms TQ12Structure.original
#print axioms TQ12Structure.scheduler
#print axioms TQ12Structure.conflict_known
#print axioms TQ12Structure.prefix_coincides
#print axioms TQ12Structure.raw_inverse
#print axioms TQ12Structure.raw_forward
#print axioms TQ12Structure.knownNZ
#print axioms TQ12Structure.improves
#print axioms TQ12Structure.guard
#print axioms TQ12Structure.tail_inverse
#print axioms TQ12Structure.flip
#print axioms TQ12Structure.forcedMinimum
#print axioms TQ12Structure.parity_zero
