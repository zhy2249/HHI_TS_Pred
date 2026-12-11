module
public import TSPred.SignMargin
@[expose] public section
namespace TSPred.TemporalAmplitude

/-- 0 for an uncoded/zero block, 1 for a block whose maximum is one,
    2 if any actually transmitted absolute level is at least two. -/
def peak : List Int → Nat
  | [] => 0
  | q::qs => max (min 2 q.natAbs) (peak qs)

theorem peak_range (qs : List Int) : peak qs ≤ 2 := by
  induction qs with
  | nil => decide
  | cons q tail ih => simp only [peak]; omega

/-- Lower median with a lower-valued tie break for spatial grid sites. -/
def median (z u v : Nat) : Nat :=
  if u+v≤z then 0 else if v≤z+u then 1 else 2

def loss (z u v k : Nat) : Nat :=
  match k with
  | 0 => u+2*v
  | 1 => z+v
  | _ => 2*z+u

theorem minimizes (z u v k : Nat) (legal : k≤2) :
    loss z u v (median z u v) ≤ loss z u v k := by
  by_cases hz : u+v≤z <;> by_cases hv : v≤z+u <;>
    rcases (show k=0 ∨ k=1 ∨ k=2 by omega) with rfl|rfl|rfl <;> simp [median,loss,hz,hv] <;> omega

/-- First and one-past-last grid sites whose top-left sample belongs to the
    clipped interval. The grid origin is shared by the two pictures. -/
def grid (x step : Nat) : Nat := (x+step-1)/step

/-- Separation of observed binary events under a shared two-regime mixture.
    The product model inside each regime is a testable assumption. -/
theorem covariance (p a₀ a₁ b₀ b₁ : Rat) :
    (1-p)*a₀*b₀+p*a₁*b₁-((1-p)*a₀+p*a₁)*((1-p)*b₀+p*b₁) =
       p*(1-p)*(a₁-a₀)*(b₁-b₀) := by grind

structure State where
  prev : List Nat
  current : List Nat
  deriving DecidableEq

def observe (s : State) (site level : Nat) : State :=
  {s with current := s.current.set site level}

def advance (s : State) (valid : Bool) (n : Nat) : State :=
  {prev := if valid then s.current else [], current := List.replicate n 0}

theorem causal (s : State) (i q : Nat) : (observe s i q).prev=s.prev := rfl

theorem inherited (s : State) (n : Nat) : (advance s true n).prev=s.current := rfl
theorem reset (s : State) (n : Nat) : (advance s false n).prev=[] := rfl

end TSPred.TemporalAmplitude
