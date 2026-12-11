module
public import TSPred.TerminalSign
@[expose] public section
namespace TSPred.TerminalBudget

/-- Relaxed original trellis domain around the winner. 32768 units are
    exactly the sign-bit deduction motivating the alternate. -/
def within (base other limit : Int) := decide (other-base≤limit)

theorem nested (a b x y : Int) (p : x≤y) (keep : within a b x=true) : within a b y=true := by
  unfold within at *;simp_all;omega

theorem no_improvement_by_one_removed_bit (a b : Int) (out : within a b 32768=false) :
    a < b-32768 := by unfold within at out;simp at out;omega

/-- In a paired measurement choose the candidate only when its genuine local
    delta is strictly negative. Pruning can only forgo those improvements. -/
def selected (fee : Int) (keep : Bool) := if keep && fee<0 then fee else 0
theorem forgone (fee : Int) (keep : Bool) :
    selected fee true≤selected fee keep ∧ selected fee keep≤0 := by
  unfold selected;split <;> try split <;> simp_all <;> omega

end TSPred.TerminalBudget
