module
public import TSPred.BracketOdds
@[expose] public section
namespace TSPred.RankBounds

/-- Native non-BDPCM TS uses p=max(|left|,|above|). Only regular
    first-pass coefficients participate. This is the native rank,
    without protection, alternate predictors or bypass-only coding. -/
def rank (p x : Nat) :=
  if x=0 then 0 else if x=p then 1 else if x<p then x+1 else x

def inverse (p r : Nat) :=
  if r=0 then 0 else if r=1 ∧ 0<p then p else if r≤p then r-1 else r

theorem roundtrip (p x : Nat) : inverse p (rank p x)=x := by
  unfold inverse rank
  grind

theorem onto (p r : Nat) : rank p (inverse p r)=r := by
  unfold inverse rank
  grind

theorem width (p x w : Nat) (hp : p≤w) (hx : x≤w) : rank p x≤w := by
  unfold rank
  grind

theorem unit (p x : Nat) (h : x>0) : rank p x=1 ↔ x=max 1 p := by
  unfold rank
  grind

theorem oneBecomesEven (p x : Nat) (h : p≥2) : rank p x=2 ↔ x=1 := by
  unfold rank
  grind

/-- 0 = no amplitude above one, 1 = unresolved, 2 = certainly above
    one. These are bounds, not the decoder's temporary coefficient array. -/
def holds (s x : Nat) := s≤2 ∧ (s=0 → x≤1) ∧ (s=2 → x≥2)
def finalClass (x : Nat) := if x≥2 then 2 else 0

theorem exact (x : Nat) : holds (finalClass x) x := by
  unfold finalClass holds
  split <;> omega

theorem join (l t a b : Nat) (x : holds l a) (y : holds t b) :
    holds (max l t) (max a b) := by
  unfold holds at *
  omega

/-- Bits made available after the gt1 decision. A rank of 1 copies
    the predictor class. For an even rank above one with high p the
    final amplitude can be one even though gt1 was true. -/
def step (before sig gt par : Nat) :=
  if sig=0 then 0 else if gt=0 then before else if par=1 ∨ before=0 then 2 else 1
def present (r : Nat) := if r=0 then 0 else 1
def large (r : Nat) := if r>1 then 1 else 0
def parity (r : Nat) := if r>1 then r%2 else 0

theorem sound (state p x : Nat) (h : holds state p) :
    let r:=rank p x
    holds (step state (present r) (large r) (parity r)) x := by
  unfold holds at *
  simp only [step,present,large,parity,rank]
  grind

theorem inductiveStep (left top a b x : Nat) (hl : holds left a) (ht : holds top b) :
    let r:=rank (max a b) x
    holds (step (max left top) (present r) (large r) (parity r)) x :=
  sound _ _ x (join _ _ _ _ hl ht)

/-- Neither branch of the ambiguous case can safely be dropped. -/
theorem ambiguity :
    rank 2 1=2 ∧ rank 2 4=4 ∧
    large 2=large 4 ∧ parity 2=parity 4 ∧ finalClass 1≠finalClass 4 := by decide

/-- Frozen-histogram hypothesis: with the same nonzero mass profile
    the gt1 probability increases by mass(1)-mass(p) when p≥2.
    Actual motion and selection can change the conditional histogram. -/
theorem oddsDirection (total unitMass targetMass : Nat)
    (decay : targetMass≤unitMass) (feasible : unitMass≤total) :
    (total-targetMass)-(total-unitMass)=unitMass-targetMass := by omega

end TSPred.RankBounds
