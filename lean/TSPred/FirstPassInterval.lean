module
public import TSPred.RankContrast
public import TSPred.SuffixPool
@[expose] public section
namespace TSPred.FirstPassInterval
open RankBounds

/-- Interval for min(3, true nonnegative level). 3 represents all
    levels at least three. No eventual pass-2 flag enters this state. -/
structure Range where
  lo : Nat
  hi : Nat
  deriving Repr, Inhabited

def valid (s : Range) (x : Nat) := s.lo≤min 3 x ∧ min 3 x≤s.hi ∧ s.hi≤3
def point (x : Nat) : Range := ⟨min 3 x,min 3 x⟩
def unionMax (a b : Range) : Range := ⟨max a.lo b.lo,max a.hi b.hi⟩

theorem known (x : Nat) : valid (point x) x := by simp only [valid,point];omega

theorem merge (a b : Range) (x y : Nat) (hx : valid a x) (hy : valid b y) :
    valid (unionMax a b) (max x y) := by
  unfold valid at *
  simp only [unionMax]
  omega

def update (s : Range) (sig gt par : Nat) : Range :=
  if sig=0 then ⟨0,0⟩
  else if gt=0 then ⟨max 1 s.lo,max 1 s.hi⟩
  else ⟨(2+par) - (if 2+par≤s.hi then 1 else 0),3⟩

/-- When gt1 is one, the smallest admissible coded rank is 2+par.
    Its inverse may subtract one only if the predictor reaches that
    rank. Larger ranks cannot lower this bound. -/
theorem propagated (s : Range) (p x : Nat) (hs : valid s p) :
    let r:=rank p x
    valid (update s (present r) (large r) (parity r)) x := by
  unfold valid at *
  simp only [update,present,large,parity,rank]
  grind

def coarse (s : Range) := if s.hi≤1 then 0 else if 2≤s.lo then 2 else 1

theorem projection (s : Range) (p x : Nat) (hs : valid s p) :
    let r:=rank p x
    coarse (update s (present r) (large r) (parity r)) =
      step (coarse s) (present r) (large r) (parity r) := by
  unfold valid at hs
  simp only [coarse,update,step,parity]
  grind

theorem commutes (s t : Range) (a b : Nat) (hs : valid s a) (ht : valid t b) :
    coarse (unionMax s t)=max (coarse s) (coarse t) := by
  unfold valid at *
  simp only [coarse,unionMax]
  grind

/-- Descending order matches the isotonic certificate. Only R109's
    already certain-high events split into the following three cells. -/
def bucket (s : Range) :=
  if coarse s≠2 then 0 else if s.lo=3 then 1 else if s.hi=3 then 2 else 3

theorem partition (s : Range) (x : Nat) (h : valid s x) :
    (bucket s≠0 ↔ coarse s=2) ∧
    (bucket s=1 → 3≤x) ∧ (bucket s=2 → s.lo=2 ∧ s.hi=3) ∧
    (bucket s=3 → x=2) := by
  unfold valid at h
  unfold bucket coarse
  grind

theorem unresolved :
    rank 0 2=2 ∧ rank 0 4=4 ∧
    large 2=large 4 ∧ parity 2=parity 4 ∧ point 2≠point 4 := by
  simp [rank,large,parity,point]

/-- For identical conditional nonzero histograms, switching a known
    predictor of 2 to a predictor m≥3 changes the gt1 hit mass by
    mass(2)-mass(m). Histograms are tested separately on real states. -/
theorem direction (mass : Nat→Nat) (total m : Nat) (hm : 3≤m)
    (decay : ∀ a b, a≤b → mass b ≤ mass a) (feasible : mass 2≤total) :
    total-mass m-(total-mass 2)=mass 2-mass m :=
  oddsDirection total (mass 2) (mass m) (decay 2 m (by omega)) feasible

end TSPred.FirstPassInterval
