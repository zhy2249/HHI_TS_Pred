module
public import TSPred.FixedQuality
@[expose] public section
namespace TSPred.CurveAttribution

/-- Exact Q15 terms for a fixed reconstruction. One and two are
    disjoint sets of events, not independent switches. The third
    term accounts for the actual CABAC renormalization chain after
    both interventions. The last term includes all byte overhead. -/
structure Ledger where
  one : Int
  two : Int
  shifts : Int
  flush : Int
  escape : Int
  sps : Int

def terms (e : Ledger) : List Int :=
  [e.one,e.two,32768*e.shifts-e.one-e.two,32768*(e.flush+e.escape+e.sps)]

theorem closure (e : Ledger) :
    (terms e).sum=32768*(e.shifts+e.flush+e.escape+e.sps) := by
  simp [terms]
  omega

/-- Corner values are exact integer multiples of a common dyadic
    unit for the output of each numerical BD calculation. The
    4! orders give weights 6,2,2,2,2,2,2,6, divided by 24.
    Keep 12 times the order average for exact arithmetic. -/
abbrev Cube := Nat → Int
def share (v : Cube) (a b c d : Nat) :=
  let gain (i : Nat):=v (i+a)-v i
  3*gain 0 + gain b + gain c + gain d + gain (b+c) +
    gain (b+d) + gain (c+d) + 3*gain (b+c+d)
def total (v : Cube) :=
  share v 1 2 4 8 + share v 2 1 4 8 + share v 4 1 2 8 + share v 8 1 2 4

theorem allocation (v : Cube) : total v=12*(v 15-v 0) := by
  simp [total,share]
  omega

def weighted (y u v : Cube) : Cube := fun i=>6*y i+u i+v i

theorem components (y u v : Cube) (a b c d : Nat) :
    share (weighted y u v) a b c d =
    6*share y a b c d+share u a b c d+share v a b c d := by
  unfold share weighted
  dsimp only
  omega

theorem null (v : Cube) (a b c d : Nat)
    (h : ∀ i, v (i+a)=v i) : share v a b c d=0 := by
  have e : v a=v 0 := by simpa using h 0
  simp [share,h,e]

/-- Threshold for a fourth matched short sequence, using the same
    unrounded component-weighted percentage units as the other three.
    This is not an imputation of a missing ordinate. -/
theorem finalMember (x y z r lowSum : Int) :
    x+y+z+r ≤ lowSum ↔ r≤lowSum-(x+y+z) := by omega

end TSPred.CurveAttribution
