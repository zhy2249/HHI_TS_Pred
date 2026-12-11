module
public import TSPred.TemporalAmplitude
@[expose] public section
namespace TSPred.TemporalZero

/-- Empty, less than half, exactly half, above half, full.
    The unavailable sentinel is handled outside this function. -/
def band (k n : Nat) := if k=0 then 0 else if k=n then 4 else if 2*k<n then 1 else if 2*k=n then 2 else 3

theorem legal (k n : Nat) : band k n ≤ 4 := by
  unfold band; split <;> repeat' first | split | decide

theorem reverse (k n : Nat) (pos : 0<n) (le : k≤n) : band (n-k) n + band k n = 4 := by
  unfold band
  repeat' first | split | omega

def prefixCount (points : List (Nat×Nat)) (x y : Nat) :=
  (points.filter fun p => decide (p.1<x ∧ p.2<y)).length

def inside (points : List (Nat×Nat)) (x y X Y : Nat) :=
  (points.filter fun p => decide (x≤p.1 ∧ p.1<X ∧ y≤p.2 ∧ p.2<Y)).length

theorem rectangle (s : List (Nat×Nat)) (x y X Y : Nat) (hx : x≤X) (hy : y≤Y) :
    prefixCount s X Y+prefixCount s x y=prefixCount s x Y+prefixCount s X y+inside s x y X Y := by
  induction s with
  | nil => rfl
  | cons p ps ih =>
    rcases p with ⟨a,b⟩
    have hx₀ : x≤a ↔ ¬a<x := by omega
    have hy₀ : y≤b ↔ ¬b<y := by omega
    by_cases h₁ : a<x <;> by_cases h₂ : a<X <;> by_cases h₃ : b<y <;> by_cases h₄ : b<Y <;>
      simp [prefixCount,inside,hx₀,hy₀,h₁,h₂,h₃,h₄] at ih ⊢ <;> omega

/-- Hurdle factorization for a fixed actually emitted syntax path. -/
theorem hurdle_price (g g' tail tail' : Int) (coded : Bool) :
   (g'+(if coded then tail' else 0))-(g+(if coded then tail else 0)) =
      (g'-g)+(if coded then tail'-tail else 0) := by cases coded <;> simp <;> omega

/-- Reduction in squared probability error from splitting two populations.
    Rates in this model still have to be evaluated with actual CABAC tables. -/
theorem separation (u v p q : Rat) :
    (u+v)*(u*p^2+v*q^2)-(u*p+v*q)^2=u*v*(p-q)^2 := by grind

end TSPred.TemporalZero
