module
public import TSPred.ArithmeticCost
public import TSPred.FixedQuality

@[expose] public section
namespace TSPred.WindowCharge

/-- R86 relative to R82, R87 relative to R86 and R89 relative to R87.
    All are computed on identical real decisions. The state effects of
    CABAC renormalization are measured by independent arithmetic writers. -/
structure Charge where
  fractional : Int
  interval : Int
  shifts : Int
  flush : Int
  escape : Int
  header : Int
  deriving Repr

def paid (c : Charge) := c.shifts+c.flush+c.escape+c.header
def residual (c : Charge) :=
  (c.interval-c.fractional)+(32768*c.shifts-c.interval)+32768*(c.flush+c.escape+c.header)

theorem reconcile (c : Charge) :
    c.fractional+residual c=32768*paid c := by
  unfold residual paid
  omega

theorem chain (base : Int) (a b c : Charge) :
    32768*base + (a.fractional+b.fractional+c.fractional) +
      (residual a+residual b+residual c) = 32768*(base+paid a+paid b+paid c) := by
  have h₁ := reconcile a
  have h₂ := reconcile b
  have h₃ := reconcile c
  omega

/-- The three deltas are conditional on the same coefficient trajectory.
    D is the common distortion. This is bit-normalized fixed-decision J
    and does not equate local cost to a PCHIP integral. -/
def J (d lambda bits : Rat) := d+lambda*bits

theorem fixed_delta (d lambda r q : Rat) : J d lambda q - J d lambda r = lambda*(q-r) := by
  unfold J
  grind

/-- One observed lead picture, first 32 display positions, second 32.
    A forecast repeats only the first complete GOP. The numerator of the
    signed rate-ratio error depends on both coding gains and anchor drift. -/
theorem horizon_gap (i a b di da db : Int) :
    (di+da+db)*(i+2*a) - (di+2*da)*(i+a+b) =
      (db-da)*(i+2*a) - (di+2*da)*(b-a) := by grind

/-- Same quality knots. The log-rate error includes both the endpoint
    residuals and a slope term after recomputing PCHIP for each curve. -/
theorem segment_gap (h y₀ y₁ m₀ m₁ e₀ e₁ s₀ s₁ : Rat) :
    FixedQuality.area12 h (y₀+e₀) (y₁+e₁) (m₀+s₀) (m₁+s₁) -
    FixedQuality.area12 h y₀ y₁ m₀ m₁ - 6*h*(e₀+e₁) =
    h*h*(s₀-s₁) := by
  rw [FixedQuality.difference]
  grind

end TSPred.WindowCharge
