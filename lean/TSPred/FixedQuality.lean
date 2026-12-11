module
public import Std

/-! Exact same-distortion connection to the project's four-point PCHIP.
    y is log rate, m is the actual knot slope in log-rate per quality unit.
    The polynomial is parameterized by t=(x-x0)/h. -/
@[expose] public section
namespace TSPred.FixedQuality

def coeff2 (h y0 y1 m0 m1 : Rat) := 3*(y1-y0)-h*(2*m0+m1)
def coeff3 (h y0 y1 m0 m1 : Rat) := h*(m0+m1)-2*(y1-y0)

def area12 (h y0 y1 m0 m1 : Rat) :=
  h*(12*y0+6*h*m0+4*coeff2 h y0 y1 m0 m1+3*coeff3 h y0 y1 m0 m1)

theorem segment (h y0 y1 m0 m1 : Rat) :
    area12 h y0 y1 m0 m1 = 6*h*(y0+y1)+h*h*(m0-m1) := by
  unfold area12 coeff2 coeff3
  grind

theorem difference (h a b c d da db dc dd : Rat) :
    area12 h (a+da) (b+db) (c+dc) (d+dd)-area12 h a b c d =
       6*h*(da+db)+h*h*(dc-dd) := by
  simp only [segment]
  grind

/-- PCHIP's secants, harmonic derivatives, and edge clamping use rate
    differences. A common additive change in log rate leaves them invariant. -/
theorem secant_translation (a b t : Rat) : (b+t)-(a+t)=b-a := by grind

theorem common_ratio_area (h a b c d t : Rat) :
    area12 h (a+t) (b+t) c d - area12 h a b c d = 12*h*t := by
  simp only [segment]
  grind

/-- Rates are weighted by the native bits in each stratum, not its unit count. -/
theorem bit_weight_identity (bi bb di db : Int) :
    (bi+di)+(bb+db)-(bi+bb) = di+db := by omega

end TSPred.FixedQuality
