module
public import Std

/-! Decompose integer CABAC fractional costs at a common Current TU entrance.
    The crossed costs price an actual coefficient vector with the other path's
    pass boundaries. Only the two diagonal cells describe legal executions. -/
@[expose] public section
namespace TSPred.JAttribution

structure Prices where
  aa : Int  -- anchor mapping, anchor boundaries; entry probabilities fixed
  ba : Int  -- proposed mapping, anchor boundaries
  ab : Int  -- anchor mapping, proposed boundaries
  bb : Int  -- proposed mapping, proposed boundaries
  anchor : Int  -- sequential probability updates, anchor
  test : Int    -- sequential probability updates, proposal
deriving Repr, DecidableEq

def mapping2 (x : Prices) := (x.ba-x.aa)+(x.bb-x.ab)
def path2 (x : Prices) := (x.ab-x.aa)+(x.bb-x.ba)
def adaptation (x : Prices) := (x.test-x.bb)-(x.anchor-x.aa)

theorem complete (x : Prices) :
    mapping2 x + path2 x + 2*adaptation x = 2*(x.test-x.anchor) := by
  unfold mapping2 path2 adaptation
  omega

/-- Swapping the names of mapping and path swaps their assigned contributions. -/
theorem symmetric (x : Prices) :
    mapping2 {x with ba:=x.ab, ab:=x.ba} = path2 x := by rfl

theorem unchanged_path (x : Prices) (a : x.aa=x.ab) (b : x.ba=x.bb) :
    path2 x = 0 ∧ mapping2 x = 2*(x.ba-x.aa) := by
  unfold mapping2 path2
  omega

/-- All quantities are signed; the bin price at rank r need not be monotone. -/
def segmentCost (price : Nat → Int) (l : Nat) : Nat → Int
  | 0 => 0
  | n+1 => segmentCost price l n + (price (l+n+1) - price (l+n))

theorem threshold_sum (price : Nat → Int) (l n : Nat) :
    segmentCost price l n = price (l+n)-price l := by
  induction n with
  | zero => simp [segmentCost]
  | succ n ih => simp [segmentCost,ih,Nat.add_assoc]; omega

/-- Bit-domain comparison at a common quality. diffR is the measured rate change,
    diffD the change in squared error. The empirical secant slope (bits per unit
    distortion saved) is distinct from a native encoder's inverse lambda.
    Both slopes have a common positive fixed integer denominator scale. -/
def horizontal (scale slope diffR diffD : Int) := scale*diffR+slope*diffD

theorem slope_error (scale slope invLambda diffR diffD : Int) :
    horizontal scale slope diffR diffD - horizontal scale invLambda diffR diffD =
      (slope-invLambda)*diffD := by
  simp [horizontal,Int.sub_mul]
  omega

/-- If reconstruction is fixed, no slope estimate enters the same-quality comparison. -/
theorem fixed_reconstruction (scale slope diffR : Int) :
    horizontal scale slope diffR 0 = scale*diffR := by simp [horizontal]

end TSPred.JAttribution
