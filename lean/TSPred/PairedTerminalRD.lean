module
public import TSPred.SoftSyndrome
@[expose] public section
namespace TSPred.PairedTerminalRD

structure Local where
  payload : Int
  sse : Int
  enabled : Bool
  exception : Bool
deriving Repr

def bits (a : Local) (z o : Int) := a.payload + if a.enabled then (if a.exception then o else z) else 0
/-- Lambda is its encoder binary64 value expressed as a positive rational
    n/d. Prices are the exact native Q15 fractional-bit units. -/
def objective (a : Local) (z o n d : Int) := n*bits a z o + 32768*d*a.sse

theorem compare_exact (a b : Local) (z o den num : Int) (p : 0<num) :
    bits b z o + ((32768*den*(b.sse-a.sse))/num) < bits a z o ↔
    objective b z o num den < objective a z o num den := by
  have e : bits b z o + 32768*den*(b.sse-a.sse)/num < bits a z o ↔
    32768*den*(b.sse-a.sse)/num < bits a z o-bits b z o := by omega
  rw [e,Int.ediv_lt_iff_lt_mul p];unfold objective;grind

def choose (a b : Local) (legal : Bool) (z o n d : Int) :=
  if legal && objective b z o n d<objective a z o n d then b else a

theorem retained (a b : Local) (legal : Bool) (z o n d : Int) :
    objective (choose a b legal z o n d) z o n d ≤ objective a z o n d ∧
    (legal=true → objective (choose a b legal z o n d) z o n d ≤ objective b z o n d) := by
  unfold choose;split <;> simp_all <;> omega

/-- Explicit counterexample to equating a cheaper local choice with a closed-loop
    improvement: even one subsequent squared error contains a cross-term. -/
theorem propagated (e v : Int) : (e+v)*(e+v)-e*e = 2*e*v+v*v := by grind

end TSPred.PairedTerminalRD
