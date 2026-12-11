module
public import TSPred.NativePartition
public import Std

/-! R26. The support endpoint is explicitly decoded. Its scan index distinguishes
    a singleton at index zero from a positive last index before its magnitude signs
    and thresholds are read. Track a native parent and one child per class. -/
@[expose] public section
namespace TSPred.LastMagnitude
open TSPred.NativePartition

def singleton (last : Nat) := decide (last = 0)

theorem only_possible_site {last i : Nat} (atZero : singleton last) (within : i ≤ last) : i = 0 := by
  simp [singleton] at atZero
  omega

def bin (a k : Nat) := decide (k < a)

def emitted (a k : Nat) := 1 ≤ k ∧ k ≤ 7 ∧ k ≤ a

theorem first_false {a k : Nat} (visit : emitted a k) (stop : bin a k = false) : a = k := by
  simp [bin] at stop
  unfold emitted at visit
  omega

/-- For an arbitrary already-seen trace, endpoint likelihoods can be multiplied
    without a logarithm. The predictive numerator is the sum of expert masses
    AFTER the observed bit, denominator is the previous sum times the grid. -/
structure Mass where
  a : Nat
  c : Nat
deriving Repr,DecidableEq

def advance (w : Mass) (f : Nat × Nat) : Mass := ⟨w.a*f.1, w.c*f.2⟩
def total (w : Mass) := w.a+w.c
def likelihood (which : Bool) (events : List (Nat × Nat)) :=
  (events.map (fun p => if which then p.2 else p.1)).prod

theorem endpoints (w : Mass) (events : List (Nat × Nat)) :
    events.foldl advance w = ⟨w.a*likelihood false events, w.c*likelihood true events⟩ := by
  induction events generalizing w with
  | nil => simp [likelihood]
  | cons p xs ih => simp [likelihood,advance,ih,Nat.mul_assoc]

/-- Equal-prior mixture with exact arithmetic loses at most a factor two in
    probability (one bit per independent reset) against either causal expert. -/
theorem mixture_oracle (events : List (Nat × Nat)) :
    max (likelihood false events) (likelihood true events) ≤
      total (events.foldl advance ⟨1,1⟩) := by
  rw [endpoints]
  simp [total]; omega

def grid := 32768
def weights := 16777216
def unit (raw : Nat) := 64*(raw/64)+32
def charge (p : Nat) (bit : Bool) := if bit then p else grid-p

def mixture (w a c : Nat) := (weights-w)*a+w*c
def roundDiv (num den : Nat) := (num+den/2)/den

def forecast (w parent child : Nat) :=
  let q := min (grid-1) (max 1 (roundDiv (mixture w (unit parent) (unit child)) weights))
  if q/64 = parent/64 then parent else q

def posterior (w parent child : Nat) (bit : Bool) :=
  let a := charge (unit parent) bit
  let c := charge (unit child) bit
  min (weights-1) (max 1 (roundDiv (w*c*weights) (mixture w a c)))

theorem posterior_range (w p c : Nat) (b : Bool) :
    0 < posterior w p c b ∧ posterior w p c b < weights := by
  simp only [posterior,weights]
  omega

/-- Posterior successes use only bins actually decoded. An absent child takes
    the whole native initialization (two stored states, two effective states,
    rates, weight and offsets), hence its first probability equals the parent. -/
def chooseChild (parent : Model) (stored : Option Model) := stored.getD parent

theorem first_forecast {p w : Nat} (legal : p < grid) (weightOk : w ≤ weights) :
    forecast w p p = p := by
  have partition : (weights-w)+w = weights := by omega
  have same : mixture w (unit p) (unit p)=weights*unit p := by
    unfold mixture; rw [← Nat.add_mul,partition]
  have rounded : roundDiv (weights*unit p) weights = unit p := by
    unfold roundDiv weights
    omega
  have lo : 1 ≤ unit p := by unfold unit; omega
  have hi : unit p ≤ grid-1 := by unfold unit grid at *; omega
  have idx : unit p/64 = p/64 := by unfold unit; omega
  simp [forecast,same,rounded,Nat.max_eq_right lo,Nat.min_eq_right hi,idx]

end TSPred.LastMagnitude
