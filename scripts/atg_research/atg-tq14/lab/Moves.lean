import Std
namespace TQ14Moves
-- Entries are remaining unsigned distances to the target, restricted to ONE parity lane.
-- The intermediate after one token is not exposed: only the two-token action is atomic.
inductive Token : List Nat → List Nat → Prop where
 | here (a:Nat) (l:List Nat) : Token ((a+1)::l) (a::l)
 | there (a:Nat) {l m:List Nat} : Token l m → Token (a::l) (a::m)
def atomic (l m:List Nat) := ∃v, Token l v ∧ Token v m
inductive Plan : Nat → List Nat → Prop where
 | finish {l:List Nat} (h:l.sum=0) : Plan 0 l
 | next {l m:List Nat} {k:Nat} (e:atomic l m) (p:Plan k m) : Plan (k+1) l

theorem token_sum {l v:List Nat} (h:Token l v) : l.sum=v.sum+1 := by
 induction h with
 | here a l => simp;omega
 | there a h ih =>simp;omega
theorem token_length {l v:List Nat} (h:Token l v) : l.length=v.length := by
 induction h with
 | here => rfl
 | there a h ih =>simp [ih]
theorem token_pos (l:List Nat) (h:0<l.sum) : ∃m, Token l m := by
 induction l with
 | nil => simp at h
 | cons a l ih =>
   cases a with
   | zero =>
     have z:0<l.sum:=by simpa using h
     obtain ⟨m,g⟩:=ih z
     exact ⟨0::m,.there 0 g⟩
   | succ a => exact ⟨a::l,.here a l⟩
theorem two {l m:List Nat} (e:atomic l m) : l.sum=m.sum+2 := by
 obtain ⟨v,f,g⟩:=e;have t:=token_sum f;have u:=token_sum g;omega
theorem same_lane {l m:List Nat} (h:atomic l m) : l.sum%2=m.sum%2 := by
 have a:=two h;omega
theorem takePair (l:List Nat) (h:2≤l.sum) : ∃m, atomic l m := by
 obtain ⟨v,g⟩:=token_pos l (by omega)
 have a:=token_sum g
 obtain ⟨m,q⟩:=token_pos v (by omega)
 exact ⟨m,v,g,q⟩
theorem exact_length (l:List Nat) (k:Nat) : Plan k l ↔ l.sum=2*k := by
 constructor
 · intro h
   induction h with
   | finish h =>simpa
   | next e _ ih =>have t:=two e;omega
 · intro h
   induction k generalizing l with
   | zero =>exact .finish h
   | succ k ih =>
     obtain ⟨m,q⟩:=takePair l (by omega)
     have g:=two q
     exact .next q (ih m (by omega))
theorem reachable (l:List Nat) (h:l.sum%2=0) : Plan (l.sum/2) l :=
 (exact_length l _).mpr (by omega)
theorem no_shorter {l:List Nat} {k:Nat} (p:Plan k l) (d:Nat)
  (q:l.sum≤2*d) : k≤d := by have e:=(exact_length l k).mp p;omega
theorem both_lanes (l r:List Nat) (hl:l.sum%2=0) (hr:r.sum%2=0) :
 ∃k j, Plan k l ∧ Plan j r ∧ 2*(k+j)=l.sum+r.sum :=
 ⟨_,_,reachable l hl,reachable r hr,by omega⟩

-- Each motion decreases absolute coordinate discrepancy and stays in the level box.
def toward (a b:Nat) := if a<b then a+1 else a-1
def dist (a b:Nat) := (a-b)+(b-a)
theorem decrease (a b:Nat) (h:a≠b) : dist a b=dist (toward a b) b+1 := by
 unfold dist toward;split <;>omega
theorem in_box (a b n:Nat) (e:a≤n) (f:b≤n) : toward a b≤n := by
 unfold toward;split<;>omega
theorem parity_diff (a b:Nat) : (dist a b)%2=(a+b)%2 := by unfold dist;omega
theorem closer (a b:Nat) (h:a≠b) : min a b≤toward a b ∧ toward a b≤max a b := by
 unfold toward;split<;>omega

theorem isolated : (0:Nat)%2=2%2 ∧ 0≠2 := by decide
theorem transfer (a b:Nat) : a+1+b=a+(b+1) := by omega
theorem splitMerge : (2+0:Nat)%2=(1+1)%2 ∧ (0+2:Nat)%2=(1+1)%2 := by decide
theorem counter (a b:Nat) (x:Nat) (g:a+b≤7) (u:x≤a+b) :
 1+min a 7+(1+min b 7)=1+min x 7+(1+min (a+b-x) 7) := by omega
theorem budget_flip : 8≤(10:Nat)-1 ∧ ¬ 8≤(10:Nat)-3 := by decide
end TQ14Moves
#print axioms TQ14Moves.token_sum
#print axioms TQ14Moves.token_length
#print axioms TQ14Moves.token_pos
#print axioms TQ14Moves.two
#print axioms TQ14Moves.same_lane
#print axioms TQ14Moves.takePair
#print axioms TQ14Moves.exact_length
#print axioms TQ14Moves.reachable
#print axioms TQ14Moves.no_shorter
#print axioms TQ14Moves.both_lanes
#print axioms TQ14Moves.decrease
#print axioms TQ14Moves.in_box
#print axioms TQ14Moves.parity_diff
#print axioms TQ14Moves.closer
#print axioms TQ14Moves.isolated
#print axioms TQ14Moves.transfer
#print axioms TQ14Moves.splitMerge
#print axioms TQ14Moves.counter
#print axioms TQ14Moves.budget_flip
