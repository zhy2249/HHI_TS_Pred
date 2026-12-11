module
public import TSPred.FixedQuality
@[expose] public section
namespace TSPred.OperatingPoint

/-- Integral from a fixed quality inside one project PCHIP piece. -/
def primitive (f a b c t : Rat) := f*t+a*t^2/2+b*t^3/3+c*t^4/4
/-- An exact derivative of the quartic primitive, evaluated using the existing
    project's integration routine at four points within the same interval. -/
theorem endpoint (f a b c h : Rat) :
    48*primitive f a b c h - 36*primitive f a b c (2*h) +
    16*primitive f a b c (3*h) - 3*primitive f a b c (4*h) = 12*h*f := by
  unfold primitive;grind
end TSPred.OperatingPoint
