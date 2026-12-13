module
public import TSPred.SupportDensity
@[expose] public section
namespace TSPred.SequentialDensity
open PrefixInnovation

/-- Diagnostic only: exact integer sufficient statistics, no implicit
    machine overflow or frame-to-frame inheritance. -/
structure Stats where
  u : Int := 0
  v : Int := 0
  deriving Inhabited

def prior (initial : Int) :=
  (M*M+initial*initial-1)/(initial*initial)

def curvature (s j : Int) := s*s*variance j
def update (x : Stats) (s : Int) (e : Event) : Stats :=
  ⟨x.u+s*residual e,x.v+curvature s e.j⟩

def slope (t : Int) (x : Stats) (s j : Int) :=
  let a := t+x.v+curvature s j
  (2*M*x.u+a)/(2*a)

def row (t : Int) (x : Stats) (s j : Int) :=
  target ⟨1,s⟩ j (slope t x s j)

/-- The current curvature is public. Its label contributes to the
    numerator only AFTER the prediction. -/
theorem first (t s j : Int) (pos : 0<t) (valid : 0≤j ∧ j<512) :
    row t {} s j=j := by
  have a:=varianceRange j valid.1 valid.2
  have q : 0≤s*s := by
    rcases Int.le_total 0 s with p|p
    · exact Int.mul_nonneg p p
    · exact Int.mul_nonneg_of_nonpos_of_nonpos p p
  have z : 0≤curvature s j:=Int.mul_nonneg q (by omega)
  have e : slope t {} s j=0 := by
    simp only [slope,Int.mul_zero,Int.zero_add,Int.add_zero]
    apply Int.ediv_eq_zero_of_lt <;> omega
  unfold row
  rw [e]
  simp [target,shift,roundRow,M]
  omega

theorem certified (t s j : Int) (x : Stats) (p : 0<t+x.v+curvature s j) :
    certificate x.u (t+x.v+curvature s j) (slope t x s j) := by
  let a:=t+x.v+curvature s j
  have pa : 0<2*a := by unfold a;omega
  let b:=2*M*x.u+a
  have lo:=Int.emod_nonneg b (show 2*a≠0 by omega)
  have hi:=Int.emod_lt_of_pos b pa
  have eq:=Int.emod_add_mul_ediv b (2*a)
  change 0<a ∧ a*(2*(b/(2*a))-1)≤2*M*x.u ∧ 2*M*x.u≤a*(2*(b/(2*a))+1)
  have h : 0<a:=p
  have e : b=2*M*x.u+a:=rfl
  grind

theorem integerMinimum (t s j : Int) (x : Stats) (p : 0<t+x.v+curvature s j) (k : Int) :
    objective x.u (t+x.v+curvature s j) (slope t x s j) ≤
      objective x.u (t+x.v+curvature s j) k :=
  optimum (certified t s j x p) k

/-- Ideal, unrounded one-step potential. A>0 is prior plus old
    curvature, B=M*U and b=M*s*r. The next rational slope is B/(A+v).
    After multiplication by A*(A+v)^2, the excess over the regularized
    hindsight optimum has a computable remainder. -/
theorem potential (a b v u : Int) :
    a*(v*b*b-2*u*b*(a+v)) +
      a*(a+v)*(b+u)^2 - (a+v)^2*b^2 =
    a*(a+v)*u^2 - v^2*b^2 := by grind

/-- Rounding the rational coefficient is a separate charge, exactly
    recoverable even for adversarial labels. -/
theorem integerGap (a b v u k : Int) :
    (a+v)^2*(v*k*k-2*u*k) - (v*b*b-2*u*b*(a+v)) =
      ((a+v)*k-b)*(v*((a+v)*k+b)-2*u*(a+v)) := by grind

end TSPred.SequentialDensity
