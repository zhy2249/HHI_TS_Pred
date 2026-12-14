module
public import TSPred.SilentTrials
public import TSPred.EdgeEvidence
@[expose] public section
namespace TSPred.EdgeSurplus
open BracketOdds
open SilentTrials (far)

/-- The deployed R86 row uses only the sign of the vote difference.
    The remaining contrast is nonzero exactly for a two-vote reversal. -/
def vote (l t : Int) (k : Nat) : Int := (far l:Int)+far t-k
def unit (d : Int) := if d<0 then (-1:Int) else if d>0 then 1 else 0
def extra (l t : Int) (k : Nat) := vote l t k-unit (vote l t k)
def full : Mass := ⟨670308,473672⟩

theorem endpoints (l t : Int) (k : Nat) (h : k≤2) :
    let d:=extra l t k
    (-1:Int)≤d ∧ d≤1 ∧
    (d=1 ↔ k=0 ∧ far l=1 ∧ far t=1) ∧
    (d= -1 ↔ k=2 ∧ far l=0 ∧ far t=0) := by
  have b (a : Int) : far a≤1 := by unfold far;split <;> omega
  have x:=b l
  have y:=b t
  simp only [extra,vote,unit]
  grind

/-- Two exchangeable end indicators have conditional likelihood
    A^f (D-A)^(2-f). The two one-vote changes have exactly the
    same odds multiplier when the indicators are independent.
    This says nothing about calibration after the earlier R136 changes. -/
def like (a d f : Nat) := a^f*(d-a)^(2-f)
theorem step (a b d f : Nat) (h : f<2) :
    like a d (f+1)*like b d f*((d-a)*b) =
    like a d f*like b d (f+1)*(a*(d-b)) := by
  have : f=0 ∨ f=1 := by omega
  rcases this with rfl|rfl <;> simp [like] <;> grind

/-- In a correlated pair, allow additional joint evidence
    between zero and one more copy of the R86 likelihood ratio.
    The constraint is an empirical hypothesis, not an invariant. -/
def clamp (s : Mass) : Mass :=
  if s.up<s.down then ⟨1,1⟩
  else if s.up*full.down>full.up*s.down then full
  else s

theorem feasible (s : Mass) (h : 0<s.down) :
    0<(clamp s).down ∧ (clamp s).down≤(clamp s).up ∧
    (clamp s).up*full.down≤full.up*(clamp s).down := by
  unfold clamp full
  split
  · decide
  split
  · decide
  omega

/-- Project the fraction of weighted, reflected discordant wins
    onto the interval [1/2, A/(A+B)]. All arguments use the
    common denominator D. The check ties D to the deployed mass. -/
theorem cone (a b lo hi z x D : Int) (ha : 0≤a) (hb : 0≤b)
    (lower : lo≤x) (upper : x≤hi)
    (fit : (z=lo ∧ a*D≤(a+b)*lo) ∨ (z=hi ∧ (a+b)*hi≤a*D) ∨ (a+b)*z=a*D) :
    score a b z D ≤ score a b x D := by
  have diff : score a b x D-score a b z D =
      (a+b)*(x-z)*(x-z)+2*((a+b)*z-a*D)*(x-z) := by unfold score;grind
  have nonneg : 0≤(a+b)*(x-z)*(x-z) := by
    rw [Int.mul_assoc]
    apply Int.mul_nonneg (by omega)
    by_cases k : 0≤x-z
    · exact Int.mul_nonneg k k
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have p : 0≤2*((a+b)*z-a*D)*(x-z) := by
    rcases fit with ⟨rfl,h⟩|⟨rfl,h⟩|h
    · exact Int.mul_nonneg (by omega) (by omega)
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
    · rw [h];simp
  omega

def update (s : Mass) (l t : Int) (k j : Nat) (y : Bool) :=
  EdgeEvidence.accumulate s (extra l t k) j y
def row (s : Mass) (l t : Int) (k j : Nat) :=
  EdgeEvidence.corrected (clamp s) (extra l t k) j

theorem safe (s : Mass) (l t : Int) (k j : Nat) (a : 0<s.down) (h : j<512) :
    row s l t k j < 512 := EdgeEvidence.legal _ _ _ h (feasible s a).1

theorem noChange (s : Mass) (l t : Int) (k j : Nat) (h : -1≤vote l t k ∧ vote l t k≤1) :
    row s l t k j=j := by
  have p : extra l t k=0 := by unfold extra unit;split <;> first | omega | split <;> omega
  simp [row,EdgeEvidence.corrected,p]

end TSPred.EdgeSurplus
