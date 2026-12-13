module
public import TSPred.SuffixPool
@[expose] public section
namespace TSPred.SuffixPool

theorem feasible (d carry prev : Int) (cs : List Cell)
    (valid : certificate d carry prev cs = true) :
    ordered prev (cs.map Cell.x) = true := by
  induction cs generalizing carry prev with
  | nil => rfl
  | cons c cs ih =>
    simp only [certificate, Bool.and_eq_true, decide_eq_true_eq] at valid
    simp only [List.map_cons, ordered, Bool.and_eq_true, decide_eq_true_eq]
    exact ⟨valid.1.2.2.2.2, ih _ _ valid.2⟩

end TSPred.SuffixPool

namespace TSPred.Continuation

/-- The ordinary greater-than flags at k = 4,5,6,7 use the same table
    offset. For two latent decay rates, the posterior continuation
    probability increases with survival. a,b are the two masses on entry,
    x,y the rates with a common omitted denominator. -/
theorem gap (a b x y : Int) :
    (a+b)*(a*x*x+b*y*y)-(a*x+b*y)^2 = a*b*(x-y)^2 := by grind

theorem increasing (a b x y : Int) (ha : 0≤a) (hb : 0≤b) :
    (a*x+b*y)^2 ≤ (a+b)*(a*x*x+b*y*y) := by
  have p := Int.mul_nonneg (Int.mul_nonneg ha hb) (SuffixPool.square (x-y))
  have h := gap a b x y
  omega

/-- Sign of the calibrated residual after dividing out the native odds,
    which may themselves increase after consuming each one. The difference
    is exactly an activity-mixture term minus an adaptation term. -/
theorem competing (a b x y d p z q w : Int) :
    (a*x*x+b*y*y)*(d*(a+b)-(a*x+b*y))*p*w -
      (a*x+b*y)*(d*(a*x+b*y)-(a*x*x+b*y*y))*q*z =
    d*a*b*(x-y)^2*p*w - (a*x+b*y)*(d*(a*x+b*y)-(a*x*x+b*y*y))*(q*z-p*w) := by grind

def slot (k : Nat) := if k=1 then 1 else if k=2 then 2 else if k=3 then 0 else 3
def event (k : Nat) := if 4≤k ∧ k≤7 then k-4 else 4

theorem common_slot (k : Nat) (hk : 4≤k ∧ k≤7) :
    slot k = 3 ∧ event k < 4 ∧ event k+4=k := by
  unfold slot event
  grind

end TSPred.Continuation
