module
public import TSPred.InnovationGain
/-! R35. Decoder-observable signed curvature common to two opposing linear
    interpolants. All inputs refer to the immutable final in-loop reconstruction. -/
@[expose] public section
namespace TSPred.DirectionalInnovation
open TSPred.AmplitudeCentroid

def axis (left center right : Int) := left+right-2*center
def agreement (h v : Int) := min (max 0 h) (max (min 0 h) v)
def feature (l x r u d : Int) := agreement (axis l x r) (axis u x d)
def strictExtremum (l x r u d : Int) :=
  decide ((x<l ∧ x<r ∧ x<u ∧ x<d) ∨ (l<x ∧ r<x ∧ u<x ∧ d<x))

theorem affine_null (x hx vy : Int) :
    feature (x-hx) x (x+hx) (x-vy) (x+vy)=0 := by
  unfold feature axis agreement;omega

theorem outside_interval (l x r : Int) :
    (x<min l r ∨ max l r<x) ↔ (l-r).natAbs < (axis l x r).natAbs := by
  unfold axis;omega

def loss (h v y : Int) := y.natAbs+(h-y).natAbs+(v-y).natAbs
theorem median_optimal (h v y : Int) :
    loss h v (agreement h v)+(y-agreement h v).natAbs ≤ loss h v y := by
  unfold loss agreement
  omega

def round32 (z : Int) := if z<0 then -((-z+16)/32) else (z+16)/32
def out (lo hi x k t : Int) := clamp lo hi (x+round32 (k*t))

theorem rounding (z : Int) : -16≤32*round32 z-z ∧ 32*round32 z-z≤16 := by unfold round32;split <;> omega

/-- Quantify the cancellation lost by pooling two source-error correlations.
    T denotes squared predictor energy, S the signed error cross term. -/
theorem separate_projection (s₁ s₂ t₁ t₂ : Rat) :
    (s₁*s₁*t₂+s₂*s₂*t₁)*(t₁+t₂)-(s₁+s₂)*(s₁+s₂)*t₁*t₂ =
      (s₁*t₂-s₂*t₁)*(s₁*t₂-s₂*t₁) := by grind

end TSPred.DirectionalInnovation
