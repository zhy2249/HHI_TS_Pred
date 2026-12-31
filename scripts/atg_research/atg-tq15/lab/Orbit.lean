import Std
namespace TQ15Orbit
-- A record includes the magnitude, whether its sign is bypass, and the sign answer.
structure Rec where
  mag : Nat
  bp : Bool
  answer : Bool
  row : Nat
def twist (mask:Nat → Bool) (a:Rec) :=
 { a with answer := a.answer ^^ (a.bp && mask a.row) }
theorem invert (m:Nat → Bool) (a:Rec) : twist m (twist m a)=a := by
 cases a; simp [twist]
theorem undo (m:Nat → Bool) (l:List Rec) :
 ((l.map (twist m)).map (twist m))=l := by
 induction l with
 | nil => rfl
 | cons a l ih => simp [invert,ih]
-- old regular answers are not the recovered signs
def core (a:Rec) := (a.mag,a.bp,if a.bp then false else a.answer)
theorem projection (m:Nat → Bool) (a:Rec) : core (twist m a)=core a := by
 unfold core twist; cases a.bp <;> simp
theorem receipt (m:Nat → Bool) (l:List Rec) :
 (l.map (twist m)).map core=l.map core := by
 induction l with
 | nil => rfl
 | cons a l ih =>
   rw [List.map_cons,List.map_cons,List.map_cons,projection,ih]
def next (s:Bool×Bool) (a:Rec) := (s.2 ^^ (decide (a.mag%2=1)),s.1)
theorem exit (m:Nat → Bool) (l:List Rec) (s:Bool×Bool) :
 (l.map (twist m)).foldl next s=l.foldl next s := by
 induction l generalizing s with
 | nil => rfl
 | cons a l ih =>
   rw [List.map_cons,List.foldl_cons,List.foldl_cons,ih]
   rfl
theorem prefixCost {α : Type} (m:Nat → Bool) (l:List Rec)
 (cost:List (Nat×Bool×Bool) → α) :
 cost ((l.map (twist m)).map core)=cost (l.map core) := by rw [receipt]
theorem epChange (m:Nat → Bool) (a:Rec) (h:a.bp=true) (k:m a.row=true) :
 (twist m a).answer≠a.answer := by
 simp [twist,h,k]
theorem preserve (m:Nat → Bool) (a:Rec) (h:a.bp=false) :
 (twist m a).answer=a.answer := by simp [twist,h]
theorem wrongInference : ∃ (x y b:Bool), x≠y ∧ (x ^^ b)≠(y ^^ b) := by
 exact ⟨true,false,false,by decide⟩
end TQ15Orbit
#print axioms TQ15Orbit.invert
#print axioms TQ15Orbit.undo
#print axioms TQ15Orbit.projection
#print axioms TQ15Orbit.receipt
#print axioms TQ15Orbit.exit
#print axioms TQ15Orbit.prefixCost
#print axioms TQ15Orbit.epChange
#print axioms TQ15Orbit.preserve
#print axioms TQ15Orbit.wrongInference
