module
public import TSPred.Remap
public import TSPred.IntervalSyntax

/-! R21 feasibility study. Reorder only the parity pair in Current's rank alphabet.
    This is a decoder-visible permutation. All statements use integer magnitudes. -/
@[expose] public section
namespace TSPred.PairParity
open IntervalRank IntervalSyntax

def pairBase (r : Nat) := 2*(r/2)

def swapAt (m p base : Nat) : Prop :=
  2 ≤ base ∧ base+1 ≤ 32767 ∧ base ≤ m ∧ base < p

instance (m p base : Nat) : Decidable (swapAt m p base) :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _))

def mapRank (l u r : Nat) :=
  if swapAt (min l u) (max l u) (pairBase r) then pairBase r + (1-r%2) else r

/-- Compare the two original amplitudes available inside this exact Current pair.
    The closed-form, two-neighbour test assigns the lower energy to the even rank. -/
theorem lower_odd {l u e : Nat} (regular : 2 ≤ e) :
    energy l u (decodeLevel (max l u) (e+1)) < energy l u (decodeLevel (max l u) e) ↔
      e ≤ min l u ∧ e < max l u := by
  have n0 : e ≠ 0 := by omega
  have n1 : e ≠ 1 := by omega
  simp [decodeLevel,n0,n1,energy,gap]
  split <;> split <;> omega

theorem quotient (l u r : Nat) : mapRank l u r / 2 = r/2 := by
  unfold mapRank pairBase
  split <;> omega

theorem involution (l u r : Nat) : mapRank l u (mapRank l u r) = r := by
  have base : pairBase (mapRank l u r) = pairBase r := by simp [pairBase,quotient]
  change (if swapAt (min l u) (max l u) (pairBase (mapRank l u r)) then
            pairBase (mapRank l u r)+(1-(mapRank l u r)%2) else mapRank l u r) = r
  rw [base]
  by_cases act : swapAt (min l u) (max l u) (pairBase r)
  · simp only [act,↓reduceIte,mapRank]
    unfold pairBase
    omega
  · simp [act,mapRank]

theorem small {l u r : Nat} (h : r < 2) : mapRank l u r = r := by
  unfold mapRank
  split <;> (try simp only [swapAt,pairBase] at *) <;> omega

theorem large {l u r : Nat} (h : 2 ≤ r) : 2 ≤ mapRank l u r := by
  have := quotient l u r; omega

theorem bounded {l u r : Nat} (h : r ≤ 32767) : mapRank l u r ≤ 32767 := by
  unfold mapRank
  split <;> (try simp only [swapAt,pairBase] at *) <;> omega

theorem tail_fixed {l u r : Nat} (h : 32768 ≤ r) : mapRank l u r = r := by
  unfold mapRank
  split <;> (try simp only [swapAt,pairBase] at *) <;> omega

theorem magnitude_roundtrip (l u a : Nat) :
    decodeLevel (max l u) (mapRank l u (mapRank l u (encodeLevel (max l u) a))) = a := by
  rw [involution,decode_encode]

theorem flags (l u r : Nat) :
    (mapRank l u r = 0 ↔ r = 0) ∧ (1 < mapRank l u r ↔ 1 < r) := by
  by_cases h : r < 2
  · simp [small h]
  · have := large (l := l) (u := u) (by omega : 2 ≤ r)
    omega

theorem pass_one_bins (l u r : Nat) (last seen : Bool) :
    passOneBins (mapRank l u r) last seen = passOneBins r last seen := by
  simp only [passOneBins,(flags l u r).1,(flags l u r).2]

theorem rice_remainder (l u r : Nat) {cut : Nat} (regular : cut = 2 ∨ cut = 10) :
    (cut ≤ mapRank l u r ↔ cut ≤ r) ∧ (mapRank l u r-cut)/2 = (r-cut)/2 := by
  have := quotient l u r
  rcases regular with h | h <;> subst cut <;> omega

/-- Completeness for the path-preserving design class: fixing the gt1 outcome
    and the native CF2 Rice remainder leaves exactly two bijective labelings per pair. -/
theorem only_pair_permutations (f : Nat → Nat) (injective : ∀ a b, f a = f b → a = b)
    (fields : ∀ r, 2 ≤ r → 2 ≤ f r ∧ (f r-2)/2 = (r-2)/2) (k : Nat) (valid : 1 ≤ k) :
    (f (2*k) = 2*k ∧ f (2*k+1) = 2*k+1) ∨
      (f (2*k) = 2*k+1 ∧ f (2*k+1) = 2*k) := by
  have even := fields (2*k) (by omega)
  have odd := fields (2*k+1) (by omega)
  have distinct : f (2*k) ≠ f (2*k+1) := fun eq => by have := injective _ _ eq; omega
  omega

structure Site where
  l : Nat
  u : Nat
  r : Nat

def changed (x : Site) := mapRank x.l x.u x.r

theorem same_one (xs : List Site) (budget : Nat) (seen : Bool) :
    passOne (xs.map changed) budget seen = passOne (xs.map Site.r) budget seen := by
  induction xs generalizing budget seen with
  | nil => rfl
  | cons x tail ih =>
    have nz : (mapRank x.l x.u x.r != 0) = (x.r != 0) := by
      by_cases zero : x.r = 0
      · simp [zero,small (by decide : 0 < 2)]
      · have non := fun h => zero ((flags x.l x.u x.r).1.mp h)
        have eqFalse (v : Nat) (ne : v ≠ 0) : (v != 0) = true := by cases v <;> simp_all
        rw [eqFalse _ non,eqFalse _ zero]
    simp [passOne,changed,pass_one_bins,nz,ih]

theorem same_two (xs : List Site) (b : Nat) :
    passTwo (xs.map changed) b = passTwo (xs.map Site.r) b := by
  induction xs generalizing b with
  | nil => rfl
  | cons x tail ih => simp [passTwo,changed,quotient,ih]

structure Event where
  ctx : Nat
  bit : Bool
  flip : Bool

abbrev Price (S : Type) := S → Nat → Bool → Nat × S

def priceTrace (step : Price S) (change : Bool) (s : S) : List Event → Nat
  | [] => 0
  | e::tail =>
    let (bits,next) := step s e.ctx (if change && e.flip then !e.bit else e.bit)
    bits+priceTrace step change next tail

def tailBudget (step : Price S) (s : S) : List Event → Nat
  | [] => 0
  | e::tail =>
    let (bits,next) := step s e.ctx e.bit
    if e.flip then bits+priceTrace step false next tail else tailBudget step next tail

/-- For any deterministic CABAC transition and nonnegative native fractional price.
    States can diverge for the entire remainder of the TU after its first flip. -/
theorem finite_headroom (step : Price S) (s : S) (events : List Event) :
    priceTrace step false s events ≤ priceTrace step true s events + tailBudget step s events := by
  induction events generalizing s with
  | nil => simp [priceTrace,tailBudget]
  | cons e tail ih =>
    cases h : e.flip
    · simp [priceTrace,tailBudget,h]
      have next := ih (step s e.ctx e.bit).2
      omega
    · simp [priceTrace,tailBudget,h]

end TSPred.PairParity
