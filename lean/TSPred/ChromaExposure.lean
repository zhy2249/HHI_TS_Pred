module
public import TSPred.SuffixPool

@[expose] public section
namespace TSPred.ChromaExposure

/-- If one region is quiet with probability x/d, two disjoint
    conditionally independent equal-sized regions are both quiet with
    probability x²/d². No assumptions are made about transform scans. -/
theorem nested (x d : Int) (hx : 0 ≤ x) (hd : x ≤ d) :
    (d-x)*d ≤ d*d-x*x := by
  have eq : d*d-x*x-(d-x)*d=x*(d-x) := by grind
  have h := Int.mul_nonneg hx (show 0≤d-x by omega)
  omega

/-- Averaging two latent quiet probabilities before doubling is
    optimistic about the probability of at least one response. -/
theorem gap (a b x y d : Int) :
    ((a+b)*d)^2-(a*x+b*y)^2 -
      (a+b)*(a*(d*d-x*x)+b*(d*d-y*y)) = a*b*(x-y)^2 := by grind

theorem upper (a b x y d : Int) (ha : 0≤a) (hb : 0≤b) :
    (a+b)*(a*(d*d-x*x)+b*(d*d-y*y)) ≤ ((a+b)*d)^2-(a*x+b*y)^2 := by
  have h:=gap a b x y d
  have nn:=Int.mul_nonneg (Int.mul_nonneg ha hb) (SuffixPool.square (x-y))
  omega

/-- If the probability of reaching the explicit CBF branch depends on
    activation, the selection odds multiply the population odds. This can
    defeat monotone transfer across content and must be audited. -/
theorem selection (hit miss keepHit keepMiss : Int) :
    hit*keepHit*miss-hit*(miss*keepMiss)=hit*miss*(keepHit-keepMiss) := by grind

/-- The observer reverses the area order to reuse the descending-odds
    certificate from R87. A plane with 1..16384 sites is admissible. -/
def bucket (logArea : Nat) := 15-logArea
theorem domain (a : Nat) (bound : a≤14) : 1≤bucket a ∧ bucket a≤15 := by
  unfold bucket
  omega
theorem larger (a b : Nat) (h : a<b) (bnd : b≤14) :
    bucket b < bucket a := by unfold bucket; omega

def channel (cr prev : Bool) := if cr then 1+prev.toNat else 0
theorem channel_bound (cr prev : Bool) : channel cr prev ≤ 2 := by
  cases cr <;> cases prev <;> decide

end TSPred.ChromaExposure
