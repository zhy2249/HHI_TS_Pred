module
public import TSPred.RankBounds
public import TSPred.ComplementOdds
@[expose] public section
namespace TSPred.RankContrast
open RankBounds BracketOdds

/-- Select a subset of the neighbour-count context. A zero predictor
    has its own native context; never pool it with known amplitude one. -/
def bucket (left top prior : Nat) :=
  if prior=2 then 2 else if prior=0 ∧ 0<left+top then 1 else 0

theorem exactLow (l t s : Nat) (h : holds s (max l t)) (active : bucket l t s=1) :
    max l t=1 := by unfold holds bucket at *;grind

theorem exactHigh (l t s : Nat) (h : holds s (max l t)) (active : bucket l t s=2) :
    2≤max l t := by unfold holds bucket at *;grind

theorem nonzero (p x : Nat) : rank p x≠0 ↔ x≠0 := by unfold rank;grind

theorem sameInput (p q l t s : Nat) (a : p=0 ↔ l=0) (b : q=0 ↔ t=0) :
    bucket p q s=bucket l t s := by unfold bucket;grind

/-- In a calibrated two-population mixture, a common native probability
    lies between conditional probabilities. Residual errors from the
    unresolved class are explicitly retained in the second identity. -/
theorem complement (low high : Int) (cal : low+high=0) (direction : 0≤high) :
    low≤0 := by omega

theorem conditional (low high other drift : Int)
    (accounting : low+high+other=drift) : low=drift-other-high := by omega

def offer (lo hi : Mass) (g j : Nat) :=
  if g=1 ∧ lo.up<lo.down then tilt lo j
  else if g=2 ∧ hi.down<hi.up then tilt hi j
  else j

theorem lowNeverRaises (lo hi : Mass) (j : Nat) (legal : j<512) (pos : 0<lo.down) :
    offer lo hi 1 j≤j := by
  by_cases h : lo.up<lo.down
  · have e := ComplementOdds.cannot_raise lo j legal pos
    have z : ComplementOdds.fit lo=lo := by
      unfold ComplementOdds.fit
      rw [Nat.min_eq_left (Nat.le_of_lt h)]
    rw [z] at e
    simpa [offer,h] using e
  · simp [offer,h]

theorem disjoint (lo hi : Mass) (g j : Nat) (cost : Nat → Int) :
    cost (offer lo hi g j)-cost j =
      (cost (offer lo seed g j)-cost j)+(cost (offer seed hi g j)-cost j) := by
  unfold offer seed
  simp
  grind

end TSPred.RankContrast
