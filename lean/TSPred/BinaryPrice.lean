module
public import TSPred.PricePolarity
public import TSPred.CF2Price

@[expose] public section
namespace TSPred.R17.BinaryPrice
open R16 R16.CF2Price

def label (s : CF2Price.Site) (bound : Bound) (aware : Bool) :=
  if aware then PricePolarity.polarity bound s.gt1 else bound

def orient (s : CF2Price.Site) (d : Bound) : CF2Price.Site :=
  { s with gt1 := prices d s.gt1 }

theorem same_levels (s : CF2Price.Site) (d : Bound) : levels (orient s d) = levels s := rfl

/-- The actual integer rate estimator, including the CF2/CF10 split. An equality
    of cross-sums avoids subtracting Q15 prices in natural-number arithmetic. -/
theorem rate_identity (s : CF2Price.Site) (d : Bound) (a : Nat) (t : Option GreaterFour) :
    let m := encodeLevel s.predictor a
    let regular := rate s true a t
    let recoded := rate (orient s d) true a t
    recoded.2 = regular.2 ∧
      recoded.1 + (if m=0 then 0 else cost s.gt1 (R17.gt m)) =
      regular.1 + (if m=0 then 0 else cost s.gt1 (flip d (R17.gt m))) := by
  by_cases z : encodeLevel s.predictor a = 0
  · simp [rate,orient,z]
  by_cases unit : encodeLevel s.predictor a = 1
  · cases flag : (d == .large) <;> simp [rate,orient,unit,prices,flip,cost,R17.gt,flag] <;> omega
  have big : encodeLevel s.predictor a > 1 := by omega
  cases flag : (d == .large) <;> cases t <;>
    simp [rate,orient,z,unit,big,prices,flip,cost,R17.gt,flag,riceBits] <;> omega

/-- Includes native clipping, rounding, candidate order, initial zero cost,
    significance, Q15 prices and the two binary64 multiplications. -/
def select (s : CF2Price.Site) (b : Bound) (aware : Bool) (t : Option GreaterFour) :=
  winner (orient s (label s b aware)) true t

theorem local_minimum (s : CF2Price.Site) (b : Bound) (aware : Bool) (t : Option GreaterFour)
    (candidate : Trial)
    (offered : candidate ∈ (options (orient s (label s b aware)) true t).1 ::
                           (options (orient s (label s b aware)) true t).2) :
    (select s b aware t).costBits.toNat ≤ candidate.costBits.toNat :=
  lowest_price _ _ _ _ offered

theorem bypass_identity (s : CF2Price.Site) (d : Bound) (a : Nat) :
    trial (orient s d) false a none = trial s false a none := rfl

end TSPred.R17.BinaryPrice
