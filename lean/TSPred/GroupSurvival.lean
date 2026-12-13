module
public import TSPred.Continuation
@[expose] public section
namespace TSPred.GroupSurvival

/-- count is the population of the entropy history bitset, not the
    writer's private bitmap over the entire TU. initSubblock has already
    inserted the current hit at the writer but not the reader. -/
def emptyBefore (count : Nat) (current : Bool) : Bool :=
  decide (count = current.toNat)

theorem exclusion (earlier : Nat) (current : Bool) :
    emptyBefore (earlier+current.toNat) current = emptyBefore earlier false := by
  simp [emptyBefore]

def node (last pos count : Nat) (current : Bool) : Nat :=
  if emptyBefore count current && pos<last then last-pos else 0

theorem sync (last pos earlier : Nat) (hit : Bool) :
    node last pos (earlier+hit.toNat) hit = node last pos earlier false := by
  simp only [node,exclusion]

theorem inferred_untouched (last earlier : Nat) (hit : Bool) :
    node last last earlier hit = 0 := by simp [node]

theorem known_nonzero (last pos earlier : Nat) (h : 0<earlier) (hit : Bool) :
    node last pos (earlier+hit.toNat) hit = 0 := by
  rw [sync]
  simp [node,emptyBefore,show earlier≠0 by omega]

/-- Unlike a regular coefficient bin, the group-presence flag never
    consumes the TS regular coefficient budget on the unhit path. -/
def afterZero (last pos budget : Nat) := (last - (pos+1),budget)

theorem countdown (last pos budget : Nat) (h : pos<last) :
    let y := afterZero last pos budget
    y.1+1=node last pos 0 false ∧ y.2=budget := by
  simp [afterZero,node,emptyBefore,h]
  omega

theorem reachable (last pos count : Nat) (bit : Bool) (bound : last<64) :
    node last pos count bit<64 := by
  unfold node
  split <;> omega

end TSPred.GroupSurvival
