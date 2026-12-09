module
public import TSPred.Supported
import Mathlib.Tactic.SplitIfs

@[expose] public section
namespace TSPred.R17

/-- Exact abstraction interface for the first TS pass. Indices are the C++ enum values. -/
inductive Bound where
  | small | unknown | large
  deriving Inhabited, DecidableEq, Repr, BEq

def Bound.index : Bound → Nat
  | .small => 0
  | .unknown => 1
  | .large => 2

def Holds : Bound → Nat → Prop
  | .small,a => a ≤ 1
  | .unknown,_ => True
  | .large,a => 1 < a

def exactBound (a : Nat) : Bound := if a > 1 then .large else .small

def merge (l u : Bound) : Bound := if l.index < u.index then u else l

theorem exact_sound (a : Nat) : Holds (exactBound a) a := by
  unfold exactBound
  split <;> simp [Holds] <;> omega

theorem merge_sound (l u : Bound) (left up : Nat) (hl : Holds l left) (hu : Holds u up) :
    Holds (merge l u) (max left up) := by
  cases l <;> cases u <;> simp [merge,Bound.index,Holds] at * <;> omega

def gt (m : Nat) := decide (m > 1)
def parity (m : Nat) := decide (m > 1 ∧ m % 2 = 1)
def flip (d : Bound) (g : Bool) : Bool := g ^^ (d == .large)

/-- Called only at a nonzero regular coefficient; other slots start small. -/
def accept (d : Bound) (g p : Bool) : Bound :=
  if !g then d else if p || decide (d = .small) then .large else .unknown

theorem flag_identity (h a : Nat) (pos : a > 0) :
    gt (encodeLevel h a) = decide (a ≠ max 1 h) := by
  apply Bool.eq_iff_iff.mpr
  unfold gt encodeLevel
  rw [decide_eq_true_eq,decide_eq_true_eq,Nat.max_def]
  split_ifs <;> omega

theorem involution (d : Bound) (g : Bool) : flip d (flip d g) = g := by
  cases d <;> cases g <;> rfl

theorem advance_sound (d : Bound) (h m : Nat) (bound : Holds d h) (pos : m > 0) :
    Holds (accept d (gt m) (parity m)) (decodeLevel h m) := by
  by_cases unit : m = 1
  · subst m
    cases d <;> simp [Holds,accept,gt,decodeLevel] at *
    all_goals split_ifs <;> omega
  have big : 1 < m := by omega
  cases d <;> by_cases odd : m % 2 = 1 <;>
    simp [Holds,accept,gt,parity,big,odd,decodeLevel,unit,show m ≠ 0 by omega] at bound ⊢
  all_goals split_ifs <;> omega

/-- No unique unit/large classification follows from an even first-pass prefix
    when the maximum is 2. The two completions differ only after that prefix. -/
theorem even_ambiguity :
    gt 2 = gt 4 ∧ parity 2 = parity 4 ∧
    decodeLevel 2 2 = 1 ∧ 1 < decodeLevel 2 4 := by decide

structure Code where
  error : Bool
  par : Bool
  ones : Nat
  remainder : Option Nat
  deriving BEq, Repr

/-- The second pass, if reached, offers four thresholds at 2,4,6,8.
    The ordinary Rice remainder uses the same native cutoff 2 or 10. -/
def pack (cut : Nat) (d : Bound) (m : Nat) : Code :=
  ⟨flip d (gt m), parity m, if cut = 10 then min 4 ((m-2)/2) else 0,
    if m ≥ cut then some ((m-cut)/2) else none⟩

def readRank (d : Bound) (c : Code) : Nat :=
  if flip d c.error then 2 + c.par.toNat + 2 * c.ones + 2 * c.remainder.getD 0 else 1

theorem read_pack (cut m : Nat) (d : Bound) (reg : cut = 2 ∨ cut = 10) (pos : m > 0) :
    readRank d (pack cut d m) = m := by
  by_cases unit : m = 1
  · simp [readRank,pack,involution,gt,unit]
  have big : m > 1 := by omega
  rcases reg with rfl | rfl <;> by_cases odd : m % 2 = 1 <;>
    simp [readRank,pack,involution,gt,parity,big,odd]
  all_goals split_ifs <;> simp only [Option.getD] <;> omega

/-- Includes preservation of the next prefix state and the flag used to debit
    regular bins. h is the maximum of already reconstructed true neighbours. -/
theorem synchronized (h a cut : Nat) (d : Bound) (pos : 0 < a) (ok : Holds d h)
    (reg : cut = 2 ∨ cut = 10) :
    let m := encodeLevel h a
    let c := pack cut d m
    let g := flip d c.error
    g = gt m ∧ accept d g c.par = accept d (gt m) (parity m) ∧
    Holds (accept d g c.par) a ∧ decodeLevel h (readRank d c) = a := by
  have positive : 0 < encodeLevel h a := by unfold encodeLevel; split_ifs <;> omega
  have good := advance_sound d h _ ok positive
  rw [decode_encode] at good
  simp only [read_pack _ _ _ reg positive,decode_encode]
  simp [pack,involution,good]

def mapRank (cut h a : Nat) := if cut = 0 then a else encodeLevel h a
def restored (cut h a : Nat) (d : Bound) :=
  if cut = 0 ∨ a = 0 then a else decodeLevel h (readRank d (pack cut d (mapRank cut h a)))

theorem bypass_zero_regular (cut h a : Nat) (d : Bound) (valid : cut = 0 ∨ cut = 2 ∨ cut = 10) :
    restored cut h a d = a := by
  unfold restored
  split
  · rfl
  · have pos : 0 < encodeLevel h a := by unfold encodeLevel; split_ifs <;> omega
    have reg : cut = 2 ∨ cut = 10 := by omega
    simp only [mapRank,show cut ≠ 0 by omega,↓reduceIte,read_pack _ _ _ reg pos,decode_encode]

/-- Swap the Q15 costs for a predicted exception. This is exactly the table
    lookup in xGetICRateTS; group-level selection remains native. -/
def prices (d : Bound) (p : Nat × Nat) := if d == .large then (p.2,p.1) else p
def cost (p : Nat × Nat) (b : Bool) := if b then p.2 else p.1

theorem price_exact (d : Bound) (p : Nat × Nat) (g : Bool) :
    cost (prices d p) g = cost p (flip d g) := by
  cases d <;> cases g <;> rfl

end TSPred.R17
