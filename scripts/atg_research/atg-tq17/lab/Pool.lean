import Std
namespace TQ17Pool
abbrev Tag := Bool × Bool
def add (a b:Tag) : Tag := (a.1 ^^ b.1,a.2 ^^ b.2)
def zero : Tag := (false,false)
-- Three disjoint excursions with labels in F2^2 always compress to two or fewer.
theorem triple (a b c:Tag) :
 let x:= add (add a b) c
 x=zero ∨ x=a ∨ x=b ∨ x=c ∨ x=add a b ∨ x=add a c ∨ x=add b c := by
 rcases a with ⟨a0,a1⟩;rcases b with ⟨b0,b1⟩;rcases c with ⟨c0,c1⟩
 cases a0 <;> cases a1 <;> cases b0 <;> cases b1 <;> cases c0 <;> cases c1 <;> decide
structure Move where
 h : Tag
 fee : Nat
def receipt : List Move → Tag
 | [] => zero
 | x::r => add x.h (receipt r)
def cost (s:List Move) : Nat := (s.map Move.fee).sum
theorem compress3 (a b c:Move) :
 ∃s:List Move, s.Sublist [a,b,c] ∧ s.length≤2 ∧ receipt s=receipt [a,b,c] ∧ cost s≤cost [a,b,c] := by
 have q:=triple a.h b.h c.h
 have eq:receipt [a,b,c]=add (add a.h b.h) c.h:=by simp [receipt,zero,add]
 rw [eq]
 rcases q with h|h|h|h|h|h|h
 · exact ⟨[],by simp [receipt,cost,zero] at *;exact h.symm⟩
 · refine ⟨[a],?_⟩;simp [receipt,cost,zero,add] at *;grind
 · refine ⟨[b],?_⟩;simp [receipt,cost,zero,add] at *;grind
 · refine ⟨[c],?_⟩;simp [receipt,cost,zero,add] at *;grind
 · refine ⟨[a,b],?_⟩
   have l:([a,b]:List Move).Sublist [a,b,c]:=by exact .cons_cons a (.cons_cons b (.cons c .slnil))
   simp [receipt,cost,zero,add,l] at *;grind
 · refine ⟨[a,c],?_⟩
   have l:([a,c]:List Move).Sublist [a,b,c]:=by exact .cons_cons a (.cons b (.cons_cons c .slnil))
   simp [receipt,cost,zero,add,l] at *;grind
 · refine ⟨[b,c],?_⟩
   have l:([b,c]:List Move).Sublist [a,b,c]:=by exact .cons a (.cons_cons b (.cons_cons c .slnil))
   simp [receipt,cost,zero,add,l] at *;grind
theorem compact (l:List Move) :
 ∃s:List Move, s.Sublist l ∧ s.length≤2 ∧ receipt s=receipt l ∧ cost s≤cost l := by
 induction l with
 | nil => exact ⟨[],by simp⟩
 | cons a l ih =>
   obtain ⟨r,p,h,q,z⟩:=ih
   have k:(a::r).Sublist (a::l):=.cons_cons a p
   have w:receipt (a::r)=receipt (a::l):=by simp [receipt,q]
   have t:cost (a::r)≤cost (a::l):=by simpa [cost] using Nat.add_le_add_left z a.fee
   by_cases b:r.length≤1
   · exact ⟨a::r,k,by simp [b],w,t⟩
   · match r with
     | [] => simp at b
     | [_] => simp at b
     | [v,u] =>
        obtain ⟨s,m,n,i,j⟩:=compress3 a v u
        exact ⟨s,m.trans k,n,i.trans w,Nat.le_trans j t⟩
     | _::_::_::_ => simp at h
end TQ17Pool
#print axioms TQ17Pool.triple
#print axioms TQ17Pool.compress3
#print axioms TQ17Pool.compact
