module
public import TSPred.SupportTransition
@[expose] public section
namespace TSPred.SupportTarget
open SupportTransition

/-- Two equally reliable measured rates minimize their joint squared loss at
    the midpoint. Writing the difference in doubled units avoids rounding. -/
theorem midpoint (a b x : Int) :
    2*((2*x-2*a)^2+(2*x-2*b)^2)-2*((b-a)^2+(a-b)^2) = 4*(2*x-a-b)^2 := by grind

/-- Same common denominator as the one-step model, using the mean of the
    two smoothed occupancies. A future occupancy is never read by a decoder. -/
def average (c : Counts) :=
  (now1 c+past1 c+2)*(past0 c+1)*(past1 c+1)

theorem average_delta (c : Counts) :
    average c-pooled c = (past1 c-now1 c)*(past0 c+1)*(past1 c+1) := by
  unfold average pooled
  grind

def brier (n k p d : Int) := k*(d-p)^2 + (n-k)*p^2

/-- This is the actual sum of the squared errors on k occupied and n−k
    empty sites. Rates and each site's error share the positive denominator d. -/
theorem brier_change (n k p q d : Int) :
    brier n k p d - brier n k q d = (q-p)*(2*k*d-n*(p+q)) := by
  unfold brier
  grind

/-- Four observed counts indexed by feature (0,1), then bit (0,1).
    Costs are the native integer prices after applying the two frozen rows. -/
def paired (a b c d u v w x : Int) := a*u+b*v+c*w+d*x
def crossed (a b c d u v w x : Int) :=
  (a+b)*((a+c)*u+(b+d)*v)+(c+d)*((a+c)*w+(b+d)*x)

/-- Cross all observed feature labels with all observed outcomes in the same
    stratum. This exact expectation preserves both marginals. A diagonal
    contingency only helps if the price cross-difference has the right sign. -/
theorem pairing (a b c d u v w x : Int) :
    (a+b+c+d)*paired a b c d u v w x - crossed a b c d u v w x =
      (a*d-b*c)*(u+x-v-w) := by unfold paired crossed; grind

end TSPred.SupportTarget
