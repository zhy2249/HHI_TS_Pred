import Std

namespace TQ10Value
def benefit (old price : Int) := max 0 (old-price)
def slack (limit excess : Int) := min limit (max 0 (limit-excess))
def top (a b : Int) := max a b
def score (a b tax : Int) := max 0 (a-b-tax)

-- The lowest two witnesses of a union with disjoint identities.
def join (a a₂ b b₂ : Int) :=
  if a ≤ b then (a,min a₂ b) else (b,min b₂ a)
theorem two (a a₂ b b₂ : Int) (ha : a≤a₂) (hb : b≤b₂) :
    join a a₂ b b₂=(min a b,min (max a b) (min a₂ b₂)) := by
  unfold join; split <;> apply Prod.ext <;> simp <;> omega
theorem extension (a b k : Int) (h : a≤b) : a+k≤b+k := by omega
theorem second_iff (a a₂ b b₂ c : Int) (ha : a≤a₂) (hb : b≤b₂) :
  (join a a₂ b b₂).2 ≤ c ↔ (a₂≤c ∨ b₂≤c ∨ (a≤c ∧ b≤c)) := by
  rw [two _ _ _ _ ha hb];simp;omega

theorem pay_both (first second base tol : Int) (_h : first≤second) :
    (second ≤ base+tol) ↔ first-base + (second-first) ≤ tol := by omega
theorem count_failure : ((101:Int)-100 < 4-0) ∧ ((101:Int)>4) := by decide
theorem slack_exact (b x : Int) (h : b≥0) :
    slack b x=b-min b (max 0 x) := by unfold slack;omega
theorem slack_gain (a b h : Int) (p : a≤b) : slack h b ≤ slack h a := by unfold slack;omega
theorem slack_one (a h : Int) (hh : h>0) :
    slack h a > 0 ↔ a<h := by unfold slack;omega

-- C is the alternative class, R all other classes. G = gain of replacing only C.
def replaceGain (C R C' : Int) := min C R-min C' R
theorem replacement (C R C' : Int) :
    replaceGain C R C'=max 0 (R-C')-max 0 (R-C) := by unfold replaceGain; omega
theorem possible_gain (C R C' : Int) (keep : R≤C) :
    replaceGain C R C'=max 0 ((C-C')-(C-R)) := by unfold replaceGain; omega
theorem forced_loss (C R C' : Int) (take : C<R) (_g : C≤C') :
    -replaceGain C R C'=min (C'-C) (R-C) := by unfold replaceGain; omega
theorem explicit_vs_hidden (C R C' : Int) :
    replaceGain C R C' ≤ min C R - min (min C R) C' := by unfold replaceGain;omega
theorem gate (C R C' bound : Int) (h : C-C'≤bound) (v : bound≤C-R) (r : R≤C) :
    replaceGain C R C'=0 := by unfold replaceGain;omega
theorem error_guard (C R e f budget : Int) (h : f-e≤budget) (k : C-R>budget) :
    R+f<C+e := by omega

-- Binary choice under an additional loss applied to one of the two labels.
theorem realized (m a b : Int) (_h : a≤b) :
    min (a+m) b-a=min m (b-a) := by omega
theorem recovered (m a b : Int) (_h : a≤b) :
    a+m-min (a+m) b = max 0 (m-(b-a)) := by omega
theorem fair_value (m a b : Int) (h : m≥0) :
    2*min a b + m - (min a (b+m)+min (a+m) b)
      = max 0 (m-max (a-b) (b-a)) := by omega
theorem fair_vs_reference (m a b r : Int) (h : m≥0) :
    2*r+m-(min a (b+m)+min (a+m) b)=
    2*(r-min a b)+max 0 (m-max (a-b) (b-a)) := by omega
theorem fair_reservation (m a b a' b' : Int) (h : m≥0) :
    min a (b+m)+min (a+m) b-(min a' (b'+m)+min (a'+m) b') ≤
    2*(min a b-min a' b')+m := by omega
theorem joint_choice (u v x y : Int) :
    min u v + min x y ≤ min (u+x) (v+y) := by omega
theorem two_orders (a b x y : Int) :
    2*(min (a+x) (b+y)-min a b-min x y)=
    (max (a-b) (b-a))+(max (x-y) (y-x))-
    (max (a+x-b-y) (b+y-a-x)) := by omega
end TQ10Value
#print axioms TQ10Value.two
#print axioms TQ10Value.extension
#print axioms TQ10Value.second_iff
#print axioms TQ10Value.pay_both
#print axioms TQ10Value.count_failure
#print axioms TQ10Value.slack_exact
#print axioms TQ10Value.slack_gain
#print axioms TQ10Value.slack_one
#print axioms TQ10Value.replacement
#print axioms TQ10Value.possible_gain
#print axioms TQ10Value.forced_loss
#print axioms TQ10Value.explicit_vs_hidden
#print axioms TQ10Value.gate
#print axioms TQ10Value.error_guard
#print axioms TQ10Value.realized
#print axioms TQ10Value.recovered
#print axioms TQ10Value.fair_value
#print axioms TQ10Value.fair_vs_reference
#print axioms TQ10Value.fair_reservation
#print axioms TQ10Value.joint_choice
#print axioms TQ10Value.two_orders
