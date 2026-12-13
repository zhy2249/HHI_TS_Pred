module
public import TSPred.RankBounds
public import TSPred.SuffixPool
@[expose] public section
namespace TSPred.PassTwoRank
open RankBounds

/-- TS non-BDPCM, a completed first pass and a position actually
    visited by pass 2. At cutoff k only ranks r >= k have another bin. -/
def partialRank (k r : Nat) := if r<k then r else k+r%2
def bit (k r : Nat) := if k+2≤r then 1 else 0
def applyFlag (k a b : Nat) := if k≤a then a+2*b else a
def start (r : Nat) := if r=0 then 0 else 1+large r+parity r

theorem firstMatches (r : Nat) : start r = partialRank 2 r := by
  unfold start large parity partialRank
  grind

theorem eligible (k r : Nat) : k≤partialRank k r ↔ k≤r := by
  unfold partialRank
  split <;> omega

theorem advance (k r : Nat) (even : k%2=0) :
    applyFlag k (partialRank k r) (bit k r) = partialRank (k+2) r := by
  unfold partialRank bit applyFlag
  split <;> split <;> split <;> first | omega | split <;> omega

def second (r : Nat) :=
  let a:=applyFlag 2 (start r) (bit 2 r)
  let b:=applyFlag 4 a (bit 4 r)
  let c:=applyFlag 6 b (bit 6 r)
  applyFlag 8 c (bit 8 r)

theorem completed (r : Nat) : second r = partialRank 10 r := by
  simp only [second,firstMatches]
  rw [advance 2 r (by decide),advance 4 r (by decide),advance 6 r (by decide),advance 8 r (by decide)]

theorem riceClosure (r : Nat) :
    second r + 2*((r-10)/2) = r := by
  rw [completed]
  unfold partialRank
  split <;> omega

theorem budget (remaining used : Nat) (regular : 4≤remaining) (bins : used≤4) :
    remaining-used+used=remaining := by omega

/-- Inverse mapping is evaluated on the completed pass-2 rank before
    any Rice remainder. Values above nine are indistinguishable. -/
def recover (a b r : Nat) := min 9 (inverse (max a b) r)
def cap (x : Nat) := min 9 x

theorem projected (p r : Nat) :
    min 9 (inverse (cap p) (partialRank 10 r)) = cap (inverse p r) := by
  unfold cap inverse partialRank
  grind

theorem predecessor (l t x : Nat) :
    recover (cap l) (cap t) (second (rank (max l t) x))=cap x := by
  have h : max (cap l) (cap t) = cap (max l t) := by unfold cap;omega
  rw [recover,h,completed,projected,roundtrip]

theorem carried (l t a b x : Nat) (left : a=cap l) (top : b=cap t) :
    recover a b (second (rank (max l t) x))=cap x := by
  subst a;subst b
  exact predecessor l t x

/-- An exact level up to ten is impossible from this local syntax:
    with the SAME known predictor, all previously available bits agree. -/
theorem sharp :
    rank 10 9=10 ∧ rank 10 12=12 ∧ second 10=second 12 ∧ min 10 9≠min 10 12 := by decide

/-- Exposing an upcoming rank threshold also depends on the predictor.
    Splitting a fixed magnitude profile by P alone need not raise
    the conditional odds. At a fixed trigger k, the odds increase only
    when the high-predictor tail relative to stopping mass increases. -/
theorem tail (p r k : Nat) (h : 2≤k) :
    k≤rank p r ↔ (r≠p ∧ if p<k then k≤r else k-1≤r) := by
  unfold rank
  grind

theorem conditional (surviveL stopL surviveH stopH : Int) :
    surviveH*(surviveL+stopL)-surviveL*(surviveH+stopH) =
    surviveH*stopL-surviveL*stopH := by grind

theorem reversal : bit 2 (rank 1 4)=1 ∧ bit 2 (rank 4 4)=0 ∧ rank 4 4=1 := by decide

end TSPred.PassTwoRank
