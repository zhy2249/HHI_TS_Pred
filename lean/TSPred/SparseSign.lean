module
public import TSPred.GroupParents

@[expose] public section
namespace TSPred.R8Minimax.SparseSign

/-- Special case with exactly one direct nonzero magnitude in the five-entry support. -/
def hood (left : Bool) (a : Nat) : R16.Hood :=
  if left then ⟨a,0,0,0,0⟩ else ⟨0,a,0,0,0⟩

theorem baseline (cost : Nat → Nat) (left : Bool) (a : Nat) :
    select cost (hood left a) = 0 := by
  cases left <;> by_cases h : a = 0 <;> simp [hood,select,support,h]

/-- The current negative flag is already transmitted on the regular path. -/
def act (negative : Bool) (other : Int) : R16.Action :=
  ⟨if negative == decide (other < 0) then other.natAbs else 0, false⟩

theorem sign_roundtrip (q other : Int) (cutoff : Nat) (bdpcm : Bool) :
    let a := act (decide (q < 0)) other
    R16.withSign (decide (q < 0)) (R16.inverse a
      (R16.joinMagnitude (R16.splitMagnitude (R16.forward a q.natAbs cutoff bdpcm) cutoff) cutoff)
      cutoff bdpcm) = q := R16.signed_reconstruction _ _ _ _

theorem legal_rank (q other : Int) (limit cutoff : Nat) (bdpcm : Bool)
    (hq : q.natAbs ≤ limit) (hn : other.natAbs ≤ limit) :
    R16.forward (act (decide (q < 0)) other) q.natAbs cutoff bdpcm ≤ limit := by
  apply R16.legal_symbol _ _ _ _ _ _ hq
  simp only [act]
  split <;> omega

theorem opposite_identity (q other : Int) (different : decide (q < 0) ≠ decide (other < 0)) :
    encodeLevel (act (decide (q < 0)) other).p q.natAbs = q.natAbs := by
  simp [act,different,encodeLevel]
  split <;> omega

end TSPred.R8Minimax.SparseSign
