import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Data.Fintype.Pigeonhole

/-! E4. Bernoulli projection, discrete retention and exact closure.
The real-valued theorem and the integer certificate have different assumptions. -/
namespace E4
open Real

noncomputable def gap (p x : ℝ) : ℝ :=
  p^2 * x + p * (1-p) * (exp x - 1) - log (1-p + p * exp x)

theorem gapDerivative {p : ℝ} (hp : 0 < p) (hq : p < 1) (x : ℝ) :
    HasDerivAt (gap p) (p^2*(1-p)*(exp x - 1)^2 / (1-p + p * exp x)) x := by
  have q : 0 < 1-p := by linarith
  have pos : 0 < 1-p + p * exp x := by positivity
  have a := (hasDerivAt_id' x).const_mul (p^2)
  have b := ((hasDerivAt_exp x).sub_const 1).const_mul (p*(1-p))
  have c := (((hasDerivAt_exp x).const_mul p).const_add (1-p)).log pos.ne'
  have h := (a.add b).sub c
  convert h using 1
  · rfl
  field_simp
  ring

theorem gapMono {p : ℝ} (hp : 0 < p) (hq : p < 1) : Monotone (gap p) := by
  apply monotone_of_deriv_nonneg (fun x => (gapDerivative hp hq x).differentiableAt)
  intro x
  rw [(gapDerivative hp hq x).deriv]
  have q : 0 < 1-p := by linarith
  positivity

/-- Signed log-odds changes. Endpoints of the Bernoulli law are excluded. -/
theorem bernoulli {p : ℝ} (hp : 0 < p) (hq : p < 1) (x : ℝ) :
    log (1-p + p * exp x) - p*x ≤ p*(1-p)*(exp |x| - 1 - |x|) := by
  have q : 0 < 1-p := by linarith
  have h0 (z : ℝ) : gap z 0 = 0 := by simp [gap]
  rcases le_total 0 x with hx|hx
  · have h := gapMono hp hq hx
    rw [h0] at h
    rw [abs_of_nonneg hx]
    unfold gap at h
    linarith
  · have h := gapMono q (by linarith) (neg_nonneg.mpr hx)
    rw [h0] at h
    have eq : 1-p + p*exp x = exp x * (1-(1-p)+(1-p)*exp (-x)) := by
      rw [exp_neg]
      field_simp
      ring
    have pos : 0 < 1-(1-p)+(1-p)*exp (-x) := by
      have : 0 < 1-(1-p) := by linarith
      positivity
    rw [eq, log_mul (exp_pos x).ne' pos.ne', log_exp, abs_of_nonpos hx]
    unfold gap at h
    linarith

noncomputable def credit (g h a : ℝ) := a*g - h*(exp a-1-a)

/-- Maximizer of the unrounded concave minorant, not of the actual bitstream. -/
theorem bestStep {g h : ℝ} (hg : 0 ≤ g) (hh : 0 < h) (a : ℝ) :
    credit g h a ≤ credit g h (log (1+g/h)) := by
  let z := log (1+g/h)
  have he : h * exp z = h+g := by
    unfold z
    rw [exp_log (by positivity : 0 < 1+g/h)]
    field_simp
  have he' := mul_le_mul_of_nonneg_left (add_one_le_exp (a-z)) (show 0 ≤ h*exp z by positivity)
  rw [exp_sub, mul_assoc h (exp z) (exp a / exp z), mul_div_cancel₀ _ (exp_pos z).ne'] at he'
  change credit g h a ≤ credit g h z
  unfold credit
  rw [he] at he'
  linarith

/-- An arbitrary order of the deleted terms, with signed integer prices. -/
theorem chain {α β : Type} (cost : α → ℤ) (step : α → β → α) (w : β → ℤ)
    (s : α) (xs : List β)
    (bound : ∀ (ys : List β) (j : β), ys ++ [j] <+: xs →
       cost (step (ys.foldl step s) j) - cost (ys.foldl step s) ≤ w j) :
    cost (xs.foldl step s) - cost s ≤ (xs.map w).sum := by
  induction xs generalizing s with
  | nil => simp
  | cons x xs ih =>
    have a := bound [] x (by simp)
    have b := ih (step s x) (by
      intro ys j pre
      apply bound (x::ys) j
      obtain ⟨v, hv⟩ := pre
      exact ⟨v, congrArg (List.cons x) hv⟩)
    simp only [List.foldl_nil] at a
    simp only [List.foldl_cons, List.map_cons, List.sum_cons]
    omega

/-- Checkable weak duality, no solver correctness assumption. 'charge' may be signed. -/
theorem dual {T A : Type} [Fintype T] [Fintype A]
    (profit allowance : T → ℤ) (mu capacity : A → ℤ) (used : T → A → ℤ)
    (nonneg : ∀ j, 0 ≤ mu j)
    (single : ∀ t, profit t ≤ allowance t + ∑ j, mu j * used t j)
    (feasible : ∀ j, ∑ t, used t j ≤ capacity j) :
    ∑ t, profit t ≤ (∑ t, allowance t) + ∑ j, mu j * capacity j := by
  apply le_trans (Finset.sum_le_sum (s := Finset.univ) (fun t _ => single t))
  rw [Finset.sum_add_distrib, Finset.sum_comm (f := fun t j => mu j * used t j)]
  apply add_le_add le_rfl
  refine Finset.sum_le_sum ?_
  intro j _
  rw [← Finset.mul_sum]
  exact mul_le_mul_of_nonneg_left (feasible j) (nonneg j)

def bits (k : ℕ) := 8*((k+9)/8)

theorem closure (k : ℕ) : k+2 ≤ bits k ∧ bits k ≤ k+9 ∧ bits k % 8 = 0 := by
  unfold bits
  omega

theorem exactDifference (a b : ℕ) :
    |((bits b : ℤ) - bits a) - ((b : ℤ) - a)| ≤ 7 := by
  obtain ⟨h₁,h₂,_⟩ := closure a
  obtain ⟨h₃,h₄,_⟩ := closure b
  rw [abs_le]
  omega

theorem hdq (D R R' lam : ℝ) :
    D + lam * R' - (D + lam * R) = lam * (R'-R) := by ring
end E4

namespace E4
/-- A history read as the sum of the older token contributions. -/
def future {T C : Type} (a : ℕ → T → C → ℤ) (q : C) : ℕ → List T → ℤ
  | _, [] => 0
  | r, x::xs => a r x q + future a q (r+1) xs

theorem afterPrefix {T C : Type} (a : ℕ → T → C → ℤ) (q : C) (w h : List T) (r : ℕ) :
    future a q r (w ++ h) = future a q r w + future a q (r+w.length) h := by
  induction w generalizing r with
  | nil => simp [future]
  | cons x xs ih =>
    simp only [List.cons_append, List.length_cons, future]
    rw [ih, show r+1+xs.length=r+(xs.length+1) by omega, add_assoc (a r x q)]

/-- Minimality for arbitrary future probes, prior to clipping. -/
theorem tailCriterion {T C : Type} [Nonempty T] (a : ℕ → T → C → ℤ) (h k : List T) :
    (∀ (w : List T) q, future a q 1 (w++h) = future a q 1 (w++k)) ↔
    (∀ r q, future a q (1+r) h = future a q (1+r) k) := by
  constructor
  · intro f r q
    obtain ⟨x⟩ := ‹Nonempty T›
    have v := f (List.replicate r x) q
    rw [afterPrefix, afterPrefix, List.length_replicate] at v
    exact add_left_cancel v
  · intro f w q
    rw [afterPrefix, afterPrefix, f]

theorem widthLower {H S Q Y : Type} [Fintype H] [Fintype S]
    (state : H → S) (read : S → Q → Y)
    (sep : ∀ x y, x ≠ y → ∃ q, read (state x) q ≠ read (state y) q) :
    Fintype.card H ≤ Fintype.card S := by
  apply Fintype.card_le_of_injective state
  intro x y h
  by_contra hxy
  obtain ⟨q,m⟩ := sep x y hxy
  exact m (by rw [h])

/-- Conditional implication only. The concrete witness count is computed separately. -/
theorem width38 {k : ℕ} (h : 143427723149 ≤ 2^k) : 38 ≤ k := by
  by_contra b
  have t := Nat.pow_le_pow_right (by decide : (0:ℕ)<2) (show k ≤ 37 by omega)
  omega

theorem productUpper : 879 * 720 * 609 * 439 ≤ (2:ℕ)^38 := by decide

def pack (radix x y : ℕ) := x + radix*y

theorem unpack {r x : ℕ} (h : x < r) (y : ℕ) :
    pack r x y % r = x ∧ pack r x y / r = y := by
  have hr : 0 < r := by omega
  simp [pack,Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt h,Nat.add_mul_div_left,
    hr,Nat.div_eq_of_lt h]

theorem packBound {r x n y : ℕ} (h : x < r) (k : y < n) : pack r x y < r*n := by
  have b := Nat.mul_le_mul_left r k
  change r * (y+1) ≤ _ at b
  rw [Nat.mul_succ] at b
  unfold pack
  omega

/-- A sufficient and necessary condition on *arbitrary* positive prices
    in a rectangle. The adversary may correlate prices with signed bit changes. -/
theorem priceWorst {I : Type} [Fintype I] (d lo hi : I → ℝ) (bound : ∀ i, lo i ≤ hi i) :
    (∀ lam : I → ℝ, (∀ i, lo i ≤ lam i ∧ lam i ≤ hi i) → ∑ i, lam i * d i ≤ 0) ↔
    ∑ i, (if 0 ≤ d i then hi i else lo i) * d i ≤ 0 := by
  constructor
  · intro h
    apply h
    intro i
    split <;> simp [bound]
  · intro h lam hl
    refine le_trans (Finset.sum_le_sum ?_) h
    intro i _
    split
    · exact mul_le_mul_of_nonneg_right (hl i).2 (by assumption)
    · exact mul_le_mul_of_nonpos_right (hl i).1 (by linarith)

#print axioms bernoulli
#print axioms bestStep
#print axioms chain
#print axioms dual
#print axioms tailCriterion
#print axioms widthLower
#print axioms width38
#print axioms productUpper
#print axioms unpack
#print axioms packBound
#print axioms priceWorst
#print axioms exactDifference
end E4

namespace E4
open Real

/-- Symmetric finite difference of the weighted harmonic slope at two increasing
curves. The two coefficients multiply differences of *secant slopes*. -/
theorem harmonicDiff (u v a b A B : ℝ)
    (h : u*b + v*a ≠ 0) (H : u*B + v*A ≠ 0) :
    (u+v)*A*B/(u*B+v*A) - (u+v)*a*b/(u*b+v*a) =
      (u+v)*(u*b*B*(A-a) + v*a*A*(B-b))/((u*b+v*a)*(u*B+v*A)) := by
  field_simp
  ring

/-- Reorder the integrated change from edges to the four quality knots. -/
theorem collectKnots (t0 t1 t2 t3 r0 r1 r2 d0 d1 d2 d3 : ℝ) :
    t0*d0 + t1*d1 + t2*d2 + t3*d3 + r0*(d1-d0) + r1*(d2-d1) + r2*(d3-d2) =
      (t0-r0)*d0 + (t1+r0-r1)*d1 + (t2+r1-r2)*d2 + (t3+r2)*d3 := by ring

theorem sumKnots (a b c r0 r1 r2 : ℝ) :
    (a/2-r0) + ((a+b)/2+r0-r1) + ((b+c)/2+r1-r2) + (c/2+r2) = a+b+c := by ring

/-- Upper certificate for signed quadrature. Lower bound follows by negation. -/
theorem signedBound {ι : Type} [Fintype ι] (w d : ι → ℝ) (lo hi : ℝ)
    (mass : ∑ i, w i = 1) (bounds : ∀ i, lo ≤ d i ∧ d i ≤ hi) :
    ∑ i, w i*d i ≤ hi + (∑ i, max 0 (-w i)) * (hi-lo) := by
  have h : ∀ i, w i*d i ≤ w i*hi + max 0 (-w i)*(hi-lo) := by
    intro i
    rcases le_total 0 (w i) with hn|hn
    · rw [max_eq_left (neg_nonpos.mpr hn), zero_mul, add_zero]
      exact mul_le_mul_of_nonneg_left (bounds i).2 hn
    · rw [max_eq_right (neg_nonneg.mpr hn)]
      have b := mul_le_mul_of_nonpos_left (bounds i).1 hn
      linarith
  have lhs := Finset.sum_le_sum (s := Finset.univ) (fun i _ => h i)
  rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.sum_mul, mass, one_mul] at lhs
  exact lhs

/-- The reciprocal logarithmic mean is finite also on unchanged totals. -/
noncomputable def invMean (x y : ℝ) := if y=x then 1/x else (log y - log x)/(y-x)

theorem knotPrice (x y : ℝ) : invMean x y * (y-x) = log y - log x := by
  unfold invMean
  split
  · rename_i e
    rw [e]
    simp
  · exact div_mul_cancel₀ _ (sub_ne_zero.mpr (by assumption))

theorem actualFrameAggregate {I : Type} [Fintype I] (r s d lam : I → ℝ)
    (positive : ∀ i, 0 < lam i) :
    invMean (∑ i, r i) (∑ i, s i) *
      (∑ i, (d i + lam i * s i - (d i + lam i * r i)) / lam i)
      = log (∑ i, s i) - log (∑ i, r i) := by
  have h (i : I) : (d i + lam i * s i - (d i + lam i * r i)) / lam i = s i - r i := by
    rw [hdq, mul_div_cancel_left₀ _ (positive i).ne']
  simp_rw [h]
  rw [Finset.sum_sub_distrib, knotPrice]

#print axioms harmonicDiff
#print axioms collectKnots
#print axioms sumKnots
#print axioms signedBound
#print axioms knotPrice
#print axioms actualFrameAggregate
end E4

namespace E4
/-- A path consists of transitions with a shift count and a next integer width. -/
abbrev Engine (V : Type) := V → ℕ × V

def shifts {V : Type} : List (Engine V) → V → ℕ
  | [], _ => 0
  | f::fs, v => (f v).1 + shifts fs (f v).2

def finalState {V : Type} : List (Engine V) → V → V
  | [], v => v
  | f::fs, v => finalState fs (f v).2

theorem appendShifts {V : Type} (us vs : List (Engine V)) (p : V) :
    shifts (us++vs) p = shifts us p + shifts vs (finalState us p) := by
  induction us generalizing p with
  | nil => simp [shifts,finalState]
  | cons u us ih => simp [shifts,finalState,ih,Nat.add_assoc]

/-- Switch all not-yet-coded events back to the other partition, accounting
    for both suffix values at the SAME incoming state. -/
theorem cutSubstitution {V : Type} (pre test orig : List (Engine V)) (v : V) :
    (shifts (pre++orig) v : ℤ) = (shifts (pre++test) v : ℤ) +
      shifts orig (finalState pre v) - shifts test (finalState pre v) := by
  rw [appendShifts, appendShifts]
  omega

def charge (f : ℕ → ℤ) (p q : ℕ) := f q - f p

theorem addCharges (f : ℕ → ℤ) (p q r : ℕ) :
    charge f p q + charge f q r = charge f p r := by unfold charge; omega

/-- Closing to bytes may be non-linear; the charge identity survives it. -/
theorem allCuts (f : ℕ → ℤ) (cost : ℕ → ℕ) (n : ℕ) :
    ∑ i ∈ Finset.range n, charge f (cost i) (cost (i+1)) = charge f (cost 0) (cost n) := by
  induction n with
  | zero => simp [charge]
  | succ n ih => rw [Finset.sum_range_succ, ih, addCharges]

theorem noop {V : Type} (initial tail : List (Engine V)) (a b : Engine V) (v : V)
    (same : a (finalState initial v) = b (finalState initial v)) :
    bits (shifts (initial ++ a::tail) v) = bits (shifts (initial ++ b::tail) v) := by
  simp only [appendShifts, shifts, same]

#print axioms cutSubstitution
#print axioms allCuts
#print axioms noop
end E4

namespace E4
/-- An arithmetic word contains the high bits of the selected odd point;
    the final one marks the end and the padding bits do not enter the tag. -/
def terminalPoint (l v m M : ℕ) : ℕ :=
  let q := (l+v-2)/2
  2*(q - (q+M-m)%M) + 1

theorem terminal16 (l v m : ℕ) (hv : 64 ≤ v) (hm : m < 16) :
    let p := terminalPoint l v m 16
    l ≤ p ∧ l+v-32 ≤ p ∧ p < l+v ∧ p%2 = 1 ∧ p/2%16 = m := by
  unfold terminalPoint
  dsimp only
  omega

theorem terminal32 (l v m : ℕ) (hv : 64 ≤ v) (hm : m < 32) :
    let p := terminalPoint l v m 32
    l ≤ p ∧ l+v-64 ≤ p ∧ p < l+v ∧ p%2 = 1 ∧ p/2%32 = m := by
  unfold terminalPoint
  dsimp only
  omega

/-- Requiring an independent selector at every interval includes [0,64).
    Only 32 odd points are available there. -/
theorem terminalUpper {X : Type} [Fintype X] (point : X → ℕ)
    (limit : ∀ x, point x < 64) (odd : ∀ x, point x % 2 = 1)
    (distinct : Function.Injective point) : Fintype.card X ≤ 32 := by
  let code : X → Fin 32 := fun x => ⟨point x / 2, by have := limit x; omega⟩
  have h : Function.Injective code := by
    intro x y e
    have half : point x / 2 = point y / 2 := congrArg Fin.val e
    apply distinct
    have := odd x
    have := odd y
    omega
  simpa using Fintype.card_le_of_injective code h

/-- If the mode minimizing unmarked cost gains at most one byte,
    exact competition over marked alternatives inherits its bound. -/
theorem markedMin {I : Type} (base tagged : I → ℕ) (best : I)
    (localBound : ∀ i, tagged i ≤ base i + 1) (choose : ∀ i, tagged best ≤ tagged i) :
    ∀ i, tagged best ≤ base i + 1 :=
  fun i => Nat.le_trans (choose i) (localBound i)

#print axioms terminal16
#print axioms terminal32
#print axioms terminalUpper
#print axioms markedMin
end E4

namespace E4
#print axioms gapDerivative
#print axioms gapMono
#print axioms closure
#print axioms hdq
#print axioms afterPrefix
#print axioms appendShifts
#print axioms addCharges
end E4
