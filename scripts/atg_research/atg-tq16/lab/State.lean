import Std
namespace TQ16State
abbrev S := Bool × Bool
def step (u:S) (x:Bool) : S := (u.2 ^^ x,u.1)
def run (l:List Bool) (s:S) := l.foldl step s
def fold (s:S) : List Bool → S
 | [] => s
 | [x] => step s x
 | a::b::tail => fold (s.1 ^^ b,s.2 ^^ a) tail
theorem pairs (s:S) (a b:Bool) : step (step s a) b=(s.1 ^^ b,s.2 ^^ a) := by rfl
theorem chunks (l:List Bool) (s:S) : run l s=fold s l := by
 match l with
 | [] => rfl
 | [_] => rfl
 | a::b::tail => rw [fold];exact chunks tail _
theorem suffix (l r x:List Bool) (s:S) (e:run l s=run r s) :
 run (l++x) s=run (r++x) s := by
 simp [run,List.foldl_append] at e ⊢
 rw [e]
theorem zeroGroup (s:S) : run (List.replicate 16 false) s=s := by
 rcases s with ⟨a,b⟩;cases a <;> cases b <;> decide
theorem twoChanges (a b c:Bool) (s:S) :
 run [a,b,c] s=run [!a,b,!c] s := by
 cases s with | mk x y => cases y <;> cases a <;> cases c <;> rfl
def merge (u v:S): S:=(u.1 ^^ v.1,u.2 ^^ v.2)
def col (j:Nat) : S :=
 match j%6 with
 | 0 => (true,false)
 | 1 => (false,true)
 | 2 | 3 => (false,false)
 | 4 => (true,true)
 | _ => (true,false)
theorem nonzero (j:Nat) :
 merge (col j) (col (j+2))≠(false,false) := by
 have r:(j+2)%6=(j%6+2)%6:=by omega
 unfold col
 rw [r]
 have h:j%6=0 ∨ j%6=1 ∨ j%6=2 ∨ j%6=3 ∨ j%6=4 ∨ j%6=5:=by omega
 rcases h with h|h|h|h|h|h <;> rw [h] <;> decide
theorem coverage :
 [0,1,2].map (fun j=>merge (col j) (col (j+2))) =
 [(true,false),(false,true),(true,true)] := by decide
def recover (flag:Bool) (book:S → Nat → Nat) (s:S) (idx:Nat) :=
 if flag then some (book s idx) else none
theorem independent (b:S → Nat → Nat) (s:S) (idx:Nat) :
 recover false b s idx=none := by rfl
theorem sameAnswer (b:S → Nat → Nat) (s t:S) (i j:Nat) (p:s=t) (q:i=j) :
 recover true b s i=recover true b t j := by rw [p,q]
theorem needFaithful (b:S → Nat → Nat) (s:S) (i j:Nat)
 (h:b s i≠b s j) : i≠j := by intro e;rw [e] at h;exact h rfl
theorem noCircularity (a b:Nat) : (2*a+b)%2=b%2 := by omega
end TQ16State
#print axioms TQ16State.pairs
#print axioms TQ16State.chunks
#print axioms TQ16State.suffix
#print axioms TQ16State.zeroGroup
#print axioms TQ16State.twoChanges
#print axioms TQ16State.nonzero
#print axioms TQ16State.coverage
#print axioms TQ16State.independent
#print axioms TQ16State.sameAnswer
#print axioms TQ16State.needFaithful
#print axioms TQ16State.noCircularity
