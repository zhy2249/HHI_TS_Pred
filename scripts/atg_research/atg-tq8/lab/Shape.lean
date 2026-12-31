import Std

namespace TQ8Shape
abbrev State := Bool × Bool
def step (s : State) (p : Bool) : State := (xor s.2 p, s.1)
def walk (s : State) (l : List Bool) := l.foldl step s
def zeros (k : Nat) := List.replicate (2*k) false

theorem double_zero (s : State) : step (step s false) false=s := by
  rcases s with ⟨a,b⟩
  cases a <;> cases b <;> decide

theorem run_zeros (s : State) (k : Nat) : walk s (zeros k)=s := by
  induction k with
  | zero => rfl
  | succ k ih =>
    have h : 2*(k+1) = 2*k+1+1 := by omega
    unfold zeros
    rw [h, List.replicate_succ, List.replicate_succ]
    change walk (step (step s false) false) (zeros k) = s
    rw [double_zero, ih]

theorem any_slot (s : State) (i j : Nat) (tail : List Bool) :
  walk s (zeros i ++ [true] ++ zeros j ++ tail) = walk (step s true) tail := by
  have a : ∀ (x : State) l r, walk x (l ++ r) = walk (walk x l) r :=
    fun _ _ _ => List.foldl_append
  rw [a, a, a, run_zeros, run_zeros]
  rfl

theorem different_exit (x y : State) (h : step x true = step y true) : x=y := by
  rcases x with ⟨a,b⟩
  rcases y with ⟨c,d⟩
  cases a <;> cases b <;> cases c <;> cases d <;> revert h <;> decide

-- Score differences between the two positive-sign locations. No assumption on x,y.
theorem order_square (a b x y : Int) :
  (a*x+b*y)^2 - (b*x+a*y)^2 = (a+b)*(a-b)*(x^2-y^2) := by grind
theorem order_positive (a b x y : Int) (u : a+b>0) (v : a-b>0) (r : x^2>y^2) :
    (a*x+b*y)^2 > (b*x+a*y)^2 := by
  have e := order_square a b x y
  have t : 0 < x^2-y^2 := by omega
  have g := Int.mul_pos (Int.mul_pos u v) t
  omega

def ab (x : Int) := max x (-x)
theorem sum_abs (u v : Int) : max (ab (u+v)) (ab (u-v))=ab u + ab v := by
  unfold ab
  omega

theorem abs_mul (u z : Int) (h : u≥0) : ab (u*z) = u * ab z := by
  unfold ab
  by_cases hz : z≥0
  · have a := Int.mul_nonneg h hz
    rw [show max z (-z)=z by omega]
    omega
  · have a := Int.mul_nonneg h (show -z ≥ 0 by omega)
    rw [Int.mul_neg] at a
    rw [show max z (-z)= -z by omega, Int.mul_neg]
    omega

-- Values doubled so no division or implicit rounding is hidden.
theorem common_difference (a b x y : Int) (u : a+b ≥ 0) (v : a-b ≥ 0) :
  max (ab (2*(a*x+b*y))) (ab (2*(b*x+a*y))) =
    (a+b)*ab (x+y) + (a-b)*ab (x-y) := by
  have h1 : 2*(a*x+b*y) = (a+b)*(x+y)+(a-b)*(x-y) := by grind
  have h2 : 2*(b*x+a*y) = (a+b)*(x+y)-(a-b)*(x-y) := by grind
  rw [h1,h2,sum_abs,abs_mul _ _ u,abs_mul _ _ v]

def energy2 (g d u v : Int) := g^2+d^2-2*(g*u+d*v)
theorem correction (g d d' u v : Int) :
    energy2 g d' u v - energy2 g d u v = (d'-d)*(d'+d-2*v) := by
  unfold energy2
  grind

theorem survivor (other active gain : Int) :
    min other (active-gain) = other-max 0 (gain-(active-other)) := by omega
theorem admission_iff (other active gain : Int) :
    active-gain < other ↔ active-other < gain := by omega
theorem safe_omission (other active gain bound : Int)
    (h : gain ≤ bound) (q : bound ≤ active-other) :
    min other (active-gain) = other := by omega

theorem clip_regret (other active cost threshold : Int)
    (h : threshold < active-other) :
    other - min other (active-cost) ≤ max 0 (cost-threshold) := by omega

theorem shared_label_cost (m p e n : Int) :
    min (m+p) (e+n) - min m e - min p n ≥ 0 := by omega

theorem budget_decomposition (base fixed searched : Int) (h : searched ≤ fixed) :
    (base - searched) = (base - fixed)+(fixed - searched) ∧ 0 ≤ fixed-searched := by omega

-- Same within-pair rate before/after a contrast change, not necessarily equal across sites.
theorem rate_clearance (oldLeft oldRight newLeft newRight fee : Int)
    (a : oldLeft-oldRight > fee) (b : newLeft-newRight > fee) :
    min (oldLeft-fee) oldRight = oldRight ∧ min (newLeft-fee) newRight = newRight := by omega

theorem fee_lipschitz (l r a b e : Int) :
    ab ((min (l+e) r-min (a+e) b) - (min l r-min a b)) ≤ ab e := by
  unfold ab
  omega

-- A strict winning margin survives a common bounded error span.
theorem guaranteed_reversal (gap discount e0 e1 span : Int)
    (h : e1-e0 ≤ span) (p : discount > gap + span) :
    gap-discount+e1 < e0 := by omega

-- Triangular group map has positive contrast and retains the sum exactly.
theorem common_coordinate (a b : Int) : (a-b)+b=a := by omega

theorem local_gap_bound (a b e f : Int) :
    min (a+e) (b+f) - min a b ≤ max e f ∧ min e f ≤ min (a+e) (b+f) - min a b := by omega
end TQ8Shape
#print axioms TQ8Shape.double_zero
#print axioms TQ8Shape.run_zeros
#print axioms TQ8Shape.any_slot
#print axioms TQ8Shape.different_exit
#print axioms TQ8Shape.order_square
#print axioms TQ8Shape.order_positive
#print axioms TQ8Shape.sum_abs
#print axioms TQ8Shape.abs_mul
#print axioms TQ8Shape.common_difference
#print axioms TQ8Shape.correction
#print axioms TQ8Shape.survivor
#print axioms TQ8Shape.admission_iff
#print axioms TQ8Shape.safe_omission
#print axioms TQ8Shape.clip_regret
#print axioms TQ8Shape.shared_label_cost
#print axioms TQ8Shape.budget_decomposition
#print axioms TQ8Shape.rate_clearance
#print axioms TQ8Shape.fee_lipschitz
#print axioms TQ8Shape.guaranteed_reversal
#print axioms TQ8Shape.common_coordinate
#print axioms TQ8Shape.local_gap_bound
