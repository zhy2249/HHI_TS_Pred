module
public import TSPred.GroupParents
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.SplitIfs

@[expose] public section
namespace TSPred.R18
open R8Minimax Finset

/-- Child term in Q15 units for increasing a positive parent by one.
    The other parent is u. No monotonicity of the price table is assumed. -/
def exchange (f : Nat → Int) (t u b : Nat) : Int :=
  if t < u then 0 else
  if b = t then f (t+1) - f 1 else
  if b = t+1 then f 1 - f (t+1) else 0

theorem exact_exchange (f : Nat → Int) (t u b : Nat) (ht : 0 < t) :
    f (encodeLevel (max (t+1) u) b) - f (encodeLevel (max t u) b) = exchange f t u b := by
  by_cases high : t < u
  · rw [max_eq_right (by omega : t+1 ≤ u),max_eq_right (by omega : t ≤ u)]
    simp [exchange,high]
  rw [max_eq_left (by omega : u ≤ t+1),max_eq_left (by omega : u ≤ t)]
  by_cases one : b = t
  · subst b
    simp [encodeLevel, exchange, high, Nat.ne_of_gt ht]
  by_cases two : b = t+1
  · subst b
    simp [encodeLevel, exchange, high]
  have same : encodeLevel (t+1) b = encodeLevel t b := by
    unfold encodeLevel
    split_ifs <;> omega
  simp [same,exchange,high,one,two]

inductive Move where
  | keep | lower | raise
deriving DecidableEq, Inhabited, Repr

def level (a : Nat) : Move → Nat
  | .keep => a
  | .lower => if 1 < a then a-1 else a
  | .raise => if 0 < a ∧ a < 32767 then a+1 else a

theorem legal (a : Nat) (m : Move) (ha : a ≤ 32767) :
    level a m ≤ 32767 ∧ (level a m = 0 ↔ a = 0) ∧
    decodeLevel h (encodeLevel h (level a m)) = level a m := by
  rw [decode_encode]
  cases m <;> simp [level,ha] <;> grind

def firstMinimum (j : Move → Int) :=
  if j .lower < j .keep then
    if j .raise < j .lower then Move.raise else .lower
  else if j .raise < j .keep then .raise else .keep

theorem minimum (j : Move → Int) (a : Move) : j (firstMinimum j) ≤ j a := by
  cases a <;> unfold firstMinimum <;> split_ifs <;> omega

theorem offset (j : Move → Int) (k : Int) :
    firstMinimum (fun a => j a + k) = firstMinimum j := by
  simp [firstMinimum]

/-- Non-scaling-list inverse from Quant::dequant. Inputs use TS QP, no
    square-root scaling, dynamic range 15, and positive magnitudes ≤ 32767. -/
def shiftWeights : Array Nat :=
  #[0,63,31,21,15,12,10,9,7,7,6,5,5,4,4,4,3,3,3,3,3,3,2,2,2,2,2,2,2,2,2,2,
    1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]

def inverse (per rem a : Nat) (neg : Bool) : Int :=
  let table : Array Nat := #[40,45,51,57,64,72]
  let scale := table[rem]! * 2^(per-6)
  let s := 2^(6-per)
  let nom := fun z : Nat => (z*scale+s/2)/s
  let w := shiftWeights[a]?.getD 0
  let value := ((1024-w)*nom a + w*nom (a+1))/1024
  if neg then -(min 32768 value : Nat) else (min 32767 value : Nat)

theorem inverse_range (per rem a : Nat) (neg : Bool) :
    -32768 ≤ inverse per rem a neg ∧ inverse per rem a neg ≤ 32767 := by
  unfold inverse
  dsimp only
  split <;> omega

structure Term where
  per : Nat
  rem : Nat
  negative : Bool
  src : Int
  weight : Nat
  cut : Nat
  rice : Nat
  prices : Table

def distortion (t : Term) (a : Nat) : Int :=
  let d := t.src - inverse t.per t.rem a t.negative
  t.weight*d*d

def rankPrice (t : Term) (m : Nat) : Int :=
  if t.cut = 0 then 256*32768*Int.ofNat (riceLength m t.rice 15) else
    256*Int.ofNat (GroupParents.price (t.cut == 10) t.prices t.rice 15 m)

theorem price_bound (t : Term) (m : Nat) (hm : m ≤ 32768) (hr : t.rice ≤ 8)
    (ht : tableWithin t.prices 4294967295) :
    0 ≤ rankPrice t m ∧ rankPrice t m ≤ 2^43 := by
  have tail := rice_bound m t.rice
  have full := cf10_bound t.prices t.rice m hr hm ht
  have half : GroupParents.cf2 t.prices t.rice 15 m ≤ 2^35 := by
    have g := ht t.prices.gt1 (by simp)
    have p := ht t.prices.parity (by simp)
    have r := rice_bound ((m-2)/2) t.rice
    unfold GroupParents.cf2 bit
    split_ifs <;> omega
  unfold rankPrice GroupParents.price
  simp only [Int.ofNat_eq_natCast]
  split_ifs <;> omega

/-- The source and all three nonzero candidates have the same sign. The
    owner search rejects values outside this 15-bit experimental domain. -/
theorem distortion_bound (t : Term) (a : Nat) (hw : t.weight ≤ 2^21)
    (hs : -32768 ≤ t.src ∧ t.src ≤ 32767) (sign : t.negative = decide (t.src < 0)) :
    0 ≤ distortion t a ∧ distortion t a ≤ 2^51 := by
  have bound := inverse_range t.per t.rem a t.negative
  let q := inverse t.per t.rem a t.negative
  have same : (0 ≤ t.src ∧ 0 ≤ q) ∨ (t.src < 0 ∧ q ≤ 0) := by
    by_cases neg : t.src < 0
    · right
      exact ⟨neg, by simp [q,inverse,sign,neg]⟩
    · left
      exact ⟨by omega, by simp [q,inverse,sign,neg]⟩
  have d : (t.src-q).natAbs ≤ 32768 := by unfold q at *; omega
  have h := Nat.mul_le_mul hw (Nat.mul_le_mul d d)
  change 0 ≤ (t.weight : Int)*(t.src-q)*(t.src-q) ∧ (t.weight : Int)*(t.src-q)*(t.src-q) ≤ _
  rw [mul_assoc,← Int.natAbs_mul_self,← Int.natCast_mul]
  omega

theorem accumulator_bound (positions : Nat) (limit : positions ≤ 1024) :
    positions * (2^51 + 3*2^43) < 2^63 := by omega

/-- Empty sites are constant. Bypass prices ignore the predictor. -/
def cost (t : Term) (a h : Nat) : Int :=
  if a = 0 then 0 else distortion t a + rankPrice t (if t.cut = 0 then a else encodeLevel h a)

def delta (t : Term) (a u b : Nat) :=
  if t.cut = 0 then 0 else exchange (rankPrice t) a u b

theorem child_difference (t : Term) (a u b : Nat) (pos : 0 < a) :
    cost t b (max (a+1) u) - cost t b (max a u) = delta t a u b := by
  by_cases zero : b = 0
  · subst b
    simp [cost,delta,exchange,Ne.symm (Nat.ne_of_gt pos)]
  by_cases cut : t.cut = 0
  · simp [cost,delta,cut]
  simp only [cost, zero,cut, ↓reduceIte,delta]
  rw [← exact_exchange _ _ _ _ pos]
  omega

structure Child where
  term : Term
  magnitude : Nat
  other : Nat

def Child.price (c : Child) (a : Nat) := cost c.term c.magnitude (max a c.other)

def Child.adjustment (c : Child) (a : Nat) : Move → Int
  | .keep => 0
  | .lower => if 1 < a then -delta c.term (a-1) c.other c.magnitude else 0
  | .raise => if 0 < a ∧ a < 32767 then delta c.term a c.other c.magnitude else 0

theorem adjustment_exact (c : Child) (a : Nat) (m : Move) :
    c.adjustment a m = c.price (level a m) - c.price a := by
  cases m with
  | keep => simp [Child.adjustment,level]
  | raise =>
    by_cases h : 0 < a ∧ a < 32767
    · simpa [Child.adjustment,level,Child.price,h] using
        (child_difference c.term a c.other c.magnitude h.1).symm
    · simp [Child.adjustment,level,h]
  | lower =>
    by_cases h : 1 < a
    · have e := child_difference c.term (a-1) c.other c.magnitude (by omega)
      rw [Nat.sub_add_cancel (by omega : 1 ≤ a)] at e
      simp only [Child.adjustment,level,Child.price,h, ↓reduceIte]
      omega
    · simp [Child.adjustment,level,h]

/-- The constant omitted from the stencil is common to all three moves.
    Absent children are represented by a zero magnitude. -/
theorem stencil_choice (t : Term) (a h : Nat) (r d : Child) :
    firstMinimum (fun m => cost t (level a m) h + r.adjustment a m + d.adjustment a m) =
    firstMinimum (fun m => cost t (level a m) h + r.price (level a m) + d.price (level a m)) := by
  rw [← offset (fun m => cost t (level a m) h + r.price (level a m) + d.price (level a m))
    (-(r.price a + d.price a))]
  congr 1
  funext m
  rw [adjustment_exact,adjustment_exact]
  omega

/-- A position in the finite set of factors uses one-based coefficient
    coordinates. Missing top/left parents live on the two fixed zero axes. -/
abbrev Pos := Nat × Nat
abbrev Plane := Pos → Nat
abbrev Moves := Pos → Move
def center (i : Pos) : Pos := (i.1+1,i.2+1)
def left (i : Pos) : Pos := (i.1,i.2+1)
def up (i : Pos) : Pos := (i.1+1,i.2)
def color (p : Pos) := (p.1+2*p.2)%3

theorem three_colors (i : Pos) :
    color (center i) ≠ color (left i) ∧ color (center i) ≠ color (up i) ∧
    color (left i) ≠ color (up i) := by
  simp only [color,center,left,up]
  omega

theorem row_start (x y k : Nat) (hk : k < 3) :
    color (center (x,y)) = k ↔ x%3 = (k+y)%3 := by
  simp only [color,center]
  omega

def owner (k : Nat) (i : Pos) :=
  if color (center i) = k then center i else if color (left i) = k then left i else up i

def applyColor (q : Plane) (k : Nat) (a : Moves) : Plane :=
  fun p => if color p = k then level (q p) (a p) else q p

def termAt (t : Pos → Term) (q : Plane) (i : Pos) :=
  cost (t i) (q (center i)) (max (q (left i)) (q (up i)))

def energy (s : Finset Pos) (t : Pos → Term) (q : Plane) :=
  ∑ i ∈ s, termAt t q i

/-- Each actual factor depends on only one of the moves in this phase. -/
theorem localize (t : Pos → Term) (q : Plane) (k : Nat) (a : Moves) (i : Pos) :
    termAt t (applyColor q k a) i =
    termAt t (applyColor q k (fun _ => a (owner k i))) i := by
  obtain ⟨hl,hu,lu⟩ := three_colors i
  by_cases c : color (center i) = k
  · have l : color (left i) ≠ k := by omega
    have u : color (up i) ≠ k := by omega
    simp [termAt,applyColor,owner,c,l,u]
  by_cases l : color (left i) = k
  · have u : color (up i) ≠ k := by omega
    simp [termAt,applyColor,owner,c,l,u]
  simp [termAt,applyColor,owner,c,l]

/-- Reindex the original sum by the unique active coefficient of each term.
    Each fibre contains at most the center, right and below contributions. -/
def subtotal (s : Finset Pos) (t : Pos → Term) (q : Plane) (k : Nat) (p : Pos) (m : Move) :=
  ∑ i ∈ s with owner k i = p, termAt t (applyColor q k (fun _ => m)) i

theorem separate (s : Finset Pos) (t : Pos → Term) (q : Plane) (k : Nat) (a : Moves) :
    energy s t (applyColor q k a) =
    ∑ p ∈ s.image (owner k), subtotal s t q k p (a p) := by
  unfold energy
  rw [← sum_fiberwise_of_maps_to (g:=owner k) (t:=s.image (owner k))
    (fun i hi => mem_image_of_mem _ hi)]
  apply sum_congr rfl
  intro p _
  apply sum_congr rfl
  intro i hi
  rw [localize t q k a i,(mem_filter.mp hi).2]

def phase (s : Finset Pos) (t : Pos → Term) (q : Plane) (k : Nat) :=
  applyColor q k (fun p => firstMinimum (subtotal s t q k p))

theorem color_minimum (s : Finset Pos) (t : Pos → Term) (q : Plane) (k : Nat) (a : Moves) :
    energy s t (phase s t q k) ≤ energy s t (applyColor q k a) := by
  unfold phase
  rw [separate,separate]
  exact sum_le_sum (fun p _ => minimum (subtotal s t q k p) (a p))

theorem nonincrease (s : Finset Pos) (t : Pos → Term) (q : Plane) (k : Nat) :
    energy s t (phase s t q k) ≤ energy s t q := by
  have h := color_minimum s t q k (fun _ => .keep)
  have e : applyColor q k (fun _ => .keep) = q := by
    funext p
    simp [applyColor,level]
  rwa [e] at h

def sweep (s : Finset Pos) (t : Pos → Term) (q : Plane) :=
  phase s t (phase s t (phase s t q 0) 1) 2

theorem sweep_bound (s : Finset Pos) (t : Pos → Term) (q : Plane) :
    energy s t (sweep s t q) ≤ energy s t q :=
  le_trans (nonincrease _ _ _ 2) (le_trans (nonincrease _ _ _ 1) (nonincrease _ _ _ 0))

end TSPred.R18
