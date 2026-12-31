import Std
namespace TQ8
abbrev State := Bool × Bool
def step (s : State) (p : Bool) : State := (xor s.2 p, s.1)
def walk (s : State) (l : List Bool) := l.foldl step s
def tri (p r q : Bool) := [p,r,q]
def mask (i : Nat) : Bool := decide (i % 4 ≥ 2)
def read3 (a b c p r q : Bool) := xor (xor (a && p) (b && r)) (c && q)

theorem same_after_any_suffix (s : State) (p r q : Bool) (t : List Bool) :
    walk s (tri p r q ++ t) = walk s (tri (!p) r (!q) ++ t) := by
  have e : walk s (tri p r q) = walk s (tri (!p) r (!q)) := by
    rcases s with ⟨a,b⟩
    cases a <;> cases b <;> cases p <;> cases r <;> cases q <;> decide
  simpa only [walk, List.foldl_append] using congrArg (fun z => walk z t) e

theorem read_criterion (a b c p r q : Bool) :
    (read3 a b c p r q ≠ read3 a b c (!p) r (!q)) ↔ (a ≠ c) := by
  cases a <;> cases b <;> cases c <;> cases p <;> cases r <;> cases q <;> decide

theorem mask_separates (i : Nat) (p r q : Bool) :
    read3 (mask i) (mask (i+1)) (mask (i+2)) p r q ≠
    read3 (mask i) (mask (i+1)) (mask (i+2)) (!p) r (!q) := by
  apply (read_criterion ..).mpr
  simp [mask]
  omega

theorem period_forced (f : Nat → Bool) (h : ∀ i, f i ≠ f (i+2)) (i : Nat) :
    f i = f (i+4) := by
  have ha := h i
  have hb := h (i+2)
  change f (i+2) ≠ f (i+4) at hb
  have g : ∀ x y z : Bool, x ≠ y → y ≠ z → x=z := by decide
  exact g _ _ _ ha hb

-- Three sites in the same parity group require at least three values to separate every pair.
theorem one_bit_obstruction (a b c : Bool) :
    a = b ∨ b = c ∨ a = c := by
  cases a <;> cases b <;> cases c <;> decide

def plus (x m t r : Int) := (x - (m+t))^2+r
def minus (x m t r : Int) := (x - (m-t))^2+r

theorem boundary (x m t p n : Int) :
    plus x m t p ≤ minus x m t n ↔ p-n ≤ 4*t*(x-m) := by
  unfold plus minus
  grind

theorem pair_cost (x m t p n : Int) :
    2 * min (plus x m t p) (minus x m t n) =
    2*((x-m)^2+t^2) + p+n - max (4*t*(x-m)-(p-n)) ((p-n)-4*t*(x-m)) := by
  unfold plus minus
  grind

-- n effective observations, b total absolute projection, t and s trial half distances.
theorem distance_penalty (n b t s : Int) (h : b=n*s) :
    (n*t^2-2*b*t)-(n*s^2-2*b*s)=n*(t-s)^2 := by
  subst b
  grind

-- Fixed priced old pair; gains with and without moving to the other member.
theorem keep_or_change (base alt x y : Int) :
    base - min (base-x) (alt-y) = x + max 0 ((y-x)-(alt-base)) := by
  omega

theorem admissible (g left right : Int) (h : right-left ≤ g) :
    max left (right-g) = left := by omega

-- Cost of an implicit binary choice relative to the unconstrained minimum.
theorem opposite_charge (a b : Int) :
    (a-min a b)+(b-min a b)=max (a-b) (b-a) := by omega

theorem recheck_value (positive negative : Int) :
    positive - max 0 (positive-negative) = min positive negative := by omega

-- Free selection with one positive cost for every change, ignoring the price of its location.
theorem selection_fee (saving fee : Int) :
    saving-fee ≤ max 0 (saving-fee) ∧ 0 ≤ max 0 (saving-fee) := by omega

-- Disjoint, additive toggles. A nonempty toggling set costs at least the cheapest toggle.
theorem any_change (w : Nat → Int) (c : Int) (nc : 0 ≤ c)
    (cheap : ∀ i, c ≤ w i) (xs : List Nat) (change : xs ≠ []) :
    c ≤ (xs.map w).sum := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    have p := cheap x
    simp only [List.map_cons, List.sum_cons]
    by_cases e : xs=[]
    · simpa [e] using p
    · have q := ih e
      omega

-- If one member weakly dominates both support choices, no switch benefit is possible.
theorem subtract_common (a b k : Int) : min (a+k) (b+k) - min a b=k := by omega

-- Cost comparison on a signed projection, with arbitrary additive per-word prices.
def cv (a b : Int) := max (a-b) (b-a)
theorem two_prices (w z oldSq newSq p n : Int) :
    min (oldSq - 2*w + p) (oldSq + 2*w + n) -
    min (newSq - 2*z + p) (newSq + 2*z + n) ≥ 0 ↔
    2*(newSq-oldSq) ≤ cv (4*z) (p-n) - cv (4*w) (p-n) := by
  unfold cv
  omega

theorem price_stability (a b a' b' : Int) :
    cv (min a b) (min a' b') ≤ max (cv a a') (cv b b') := by
  unfold cv
  omega

-- This is the exact odd/even weighted edge criterion for one two-impulse toggle.
theorem separated_with_shared_tail (x y z : Bool) :
    (xor x z ≠ xor y z) ↔ x ≠ y := by
  cases x <;> cases y <;> cases z <;> decide

theorem choice_or_conflict (u v : Bool) :
    (∃ c : Bool, c=u ∧ c=v) ↔ u=v := by
  simp

theorem branch_shield (s : Int) (v : Int) :
    max (-s) v = v + max 0 (-s-v) := by omega

end TQ8
#print axioms TQ8.same_after_any_suffix
#print axioms TQ8.read_criterion
#print axioms TQ8.mask_separates
#print axioms TQ8.period_forced
#print axioms TQ8.one_bit_obstruction
#print axioms TQ8.boundary
#print axioms TQ8.pair_cost
#print axioms TQ8.distance_penalty
#print axioms TQ8.keep_or_change
#print axioms TQ8.admissible
#print axioms TQ8.opposite_charge
#print axioms TQ8.recheck_value
#print axioms TQ8.selection_fee
#print axioms TQ8.any_change
#print axioms TQ8.subtract_common
#print axioms TQ8.two_prices
#print axioms TQ8.price_stability
#print axioms TQ8.separated_with_shared_tail
#print axioms TQ8.choice_or_conflict
#print axioms TQ8.branch_shield
