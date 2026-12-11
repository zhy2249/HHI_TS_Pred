module
public import Std
@[expose] public section
namespace TSPred.ReferenceFeedback

/-- An exact factorial contrast; none of its terms is assumed to vanish. -/
theorem contrast (n i b all : Rat) :
    all-n = (i-n)+(b-n)+(all-i-b+n) := by grind

def run (step : α → β → Bool → α) (s : α) : List (β×Bool) → α
 | [] => s
 | (x,h)::xs => run step (step s x h) xs
theorem append_history (step : α→β→Bool→α) (s : α) (initial tail : List (β×Bool)) :
   run step s (initial++tail) = run step (run step s initial) tail := by
  induction initial generalizing s with
  | nil=>rfl
  | cons x xs ih=>rcases x with ⟨a,b⟩;exact ih (step s a b)

def interp (t e p : Rat) := (e+t*p)^2-e^2
theorem influence (t e p : Rat) : interp t e p=2*t*e*p+t^2*p^2 := by unfold interp;grind

/-- A robust local decision for all nonnegative distortion prices. It is an
    in-picture guarantee. Changes to subsequent predictions have a separate term. -/
theorem pareto (dr dd l : Rat) (a:dr≤0) (b:dd≤0) (p:0≤l) : dd+l*dr≤0 := by
  have h : 0≤l*(-dr) := Rat.mul_nonneg p (by grind)
  rw [Rat.mul_neg] at h
  grind
end TSPred.ReferenceFeedback
