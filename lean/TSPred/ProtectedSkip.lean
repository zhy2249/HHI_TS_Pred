module
public import TSPred.OnlineOdds
@[expose] public section
namespace TSPred.ProtectedSkip

/-- The remaining levels of the native coefficient syntax and the skip bank
    are disjoint. Baseline and online expert shares are computed before the bit. -/
def predict (lookup : Nat→Nat) (scores : List Int) (row reference : Nat) (outer : Int) :=
  let fine:=OnlineOdds.prediction lookup scores row/64
  LastMagnitude.forecast (TemporalEvidence.weight lookup outer) (64*reference+32) (64*fine+32)/64

def subtotal (xs : List (Nat×Nat)) := (xs.map (fun q=>q.1*q.2)).sum

theorem zero_weights (xs : List (Nat×Nat)) (off : ∀ p∈xs, p.1=0) :
    subtotal xs=0 ∧ OnlineOdds.denom xs=0 := by
  induction xs with
  | nil=>simp [subtotal,OnlineOdds.denom]
  | cons a xs ih=>
    have head:=off a (by simp)
    have tail:=ih (fun p hp=>off p (List.mem_cons_of_mem _ hp))
    simp_all [subtotal,OnlineOdds.denom]

theorem one_row (w r : Nat) (positive : 0<w) :
    OnlineOdds.weighted [(w,64*r+32)]/64=r := by
  simp only [OnlineOdds.weighted,OnlineOdds.numer,OnlineOdds.denom,List.map_cons,List.map_nil,List.sum_cons,List.sum_nil,Nat.add_zero]
  rw [Nat.mul_add_div positive, Nat.div_eq_of_lt (by omega : w/2<w)]
  omega

end TSPred.ProtectedSkip
