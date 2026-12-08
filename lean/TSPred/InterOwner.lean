module
public import TSPred.CF2Price

@[expose] public section
namespace TSPred.R16.InterOwner

/-- Outputs of the native separate-component reconstruction and CABAC estimate.
    Scale is the selected binary64 distScale, after the first-transform zero test. -/
structure Point where
  frac : UInt64
  distortion : UInt64
  scale : UInt64
  invalid : Bool

/-- Lossy inter TS, double multiplication followed by addition, no contraction.
    An empty non-first transform has the native MAX_DOUBLE sentinel. -/
def score (p : Point) : UInt64 :=
  if p.invalid then 0x7fefffffffffffff else
    ((Float.ofBits p.scale)*p.distortion.toFloat+p.frac.toFloat).toBits

/-- For nonnegative finite IEEE prices, the unsigned encoding preserves ordering. -/
def choose (parent candidate : Point) : Point :=
  if (score candidate).toNat < (score parent).toNat then candidate else parent

def beatsBoth (parent candidate : Point) (previous : UInt64) : Bool :=
  (score candidate).toNat < min (score parent).toNat previous.toNat

theorem offered (x y : Point) : choose x y = x ∨ choose x y = y := by
  unfold choose
  split <;> simp

theorem minimum (x y : Point) :
    (score (choose x y)).toNat = min (score x).toNat (score y).toNat := by
  unfold choose
  split <;> omega

theorem earlier_on_tie (x y : Point) (h : score x = score y) : choose x y = x := by
  simp [choose,h]

theorem improves_previous_search (x y : Point) (old : UInt64) :
    beatsBoth x y old = true ↔
      min old.toNat (score (choose x y)).toNat < min old.toNat (score x).toNat := by
  rw [minimum]
  simp only [beatsBoth,decide_eq_true_eq]
  omega

end TSPred.R16.InterOwner
