module
public import Std
public import TSPred.HurdleTemplate

/-! Training-time deterministic finite minimax problem for R29. Each candidate is
    an integer shift in the *actual* 512-row HHI fractional-bit table. The decoder
    uses only the frozen signed shift and the original raw 15-bit probability. -/
@[expose] public section
namespace TSPred.GridCalibration

def row (j : Nat) (d : Int) : Nat := min 511 (max 0 ((j : Int)+d)).toNat
def shifted (p : Nat) (d : Int) := 64*row (p/64) d + p%64

theorem native_row (p : Nat) (d : Int) : shifted p d / 64 = row (p/64) d := by
  unfold shifted
  omega

theorem legal (p : Nat) (d : Int) : shifted p d ≤ 32767 := by
  unfold shifted row
  omega

theorem neutral (p : Nat) (legal : p < 32768) : shifted p 0 = p := by
  unfold shifted row
  omega

/-- No offset outside this domain creates a distinct native table lookup. -/
theorem exhaust (p : Nat) (legal : p < 32768) (d : Int) :
    shifted p d = shifted p (max (-511) (min 511 d)) := by
  unfold shifted row
  by_cases lo : d < -511
  · have zero : (p/64 : Nat) ≤ 511 := by omega
    simp [Int.min_eq_right (by omega : d ≤ 511),Int.max_eq_left (by omega : d ≤ -511)]
    omega
  · by_cases hi : 511 < d
    · simp [Int.min_eq_left (by omega : 511 ≤ d)]; omega
    · simp [Int.min_eq_right (by omega : d ≤ 511),Int.max_eq_right (by omega : -511 ≤ d)]

def word (d : Int) := if d>0 then 2*d.natAbs-1 else 2*d.natAbs
def penalty (d : Int) := 2*(word d+1).log2*32768

structure Score where
  risk : Rat
  mean : Rat
  size : Nat
  offset : Int
deriving Repr,DecidableEq

def better (a b : Score) : Bool :=
  if a.risk != b.risk then decide (a.risk < b.risk)
  else if a.mean != b.mean then decide (a.mean < b.mean)
  else if a.size != b.size then decide (a.size<b.size)
  else decide (a.offset<b.offset)

def best (a : Score) (xs : List Score) := xs.foldl (fun x y => if better y x then y else x) a

def weak (a b : Score) : Prop :=
  a.risk<b.risk ∨ a.risk=b.risk ∧ (a.mean<b.mean ∨ a.mean=b.mean ∧
    (a.size<b.size ∨ a.size=b.size ∧ a.offset≤b.offset))

theorem total (a b : Score) : weak a b ∨ weak b a := by unfold weak; grind
theorem trans {a b c : Score} (ab : weak a b) (bc : weak b c) : weak a c := by
  unfold weak at *;grind

theorem selected (a b : Score) : weak (if better b a then b else a) a ∧ weak (if better b a then b else a) b := by
  unfold better weak
  repeat' split
  all_goals grind

theorem minimizes (a : Score) (xs : List Score) :
    weak (best a xs) a ∧ ∀ x ∈ xs, weak (best a xs) x := by
  induction xs generalizing a with
  | nil => simp [best,weak]
  | cons b xs ih =>
    let v:=if better b a then b else a
    have h:=ih v
    change weak (best v xs) a ∧ _
    constructor
    · exact trans h.1 (selected a b).1
    · intro x hx
      rcases List.mem_cons.mp hx with e|e
      · subst x;exact trans h.1 (selected a b).2
      · exact h.2 _ e

/-- If the selected worst normalized penalized change is at most zero,
    every participating sequence has nonincreasing native cost. -/
theorem per_source_guarantee (base test worstNum denominator bits : Int) (cost : Nat)
    (positive : 0 < denominator) (nativeBits : 0 ≤ bits)
    (upper : (test-base+(cost:Int))*denominator ≤ worstNum*bits) (ok : worstNum ≤ 0) :
    test ≤ base := by
  have z:=Int.mul_nonpos_of_nonpos_of_nonneg ok nativeBits
  by_cases h : test ≤ base
  · exact h
  · have positiveChange : 0 < test-base+(cost:Int) := by omega
    have contradicts := Int.mul_pos positiveChange positive
    omega

end TSPred.GridCalibration
