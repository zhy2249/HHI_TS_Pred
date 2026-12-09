module
public import TSPred.PrefixProbability
import Mathlib.Tactic.SplitIfs

@[expose] public section
namespace TSPred.R17.Partition
open PrefixProbability

/-- A category of the prefix and an arbitrary choice of binary polarity. -/
structure Cell where
  zeros : Nat
  ones : Nat
  exchange : Bool

def totals : List Cell → Nat × Nat
  | [] => (0,0)
  | h::t =>
    let (a,b) := totals t
    if h.exchange then (a+h.ones,b+h.zeros) else (a+h.zeros,b+h.ones)

def minorities : List Cell → Nat
  | [] => 0
  | h::t => min h.zeros h.ones + minorities t

def align (c : Cell) : Cell := { c with exchange := decide (c.ones > c.zeros) }

theorem lower_bound (cells : List Cell) :
    minorities cells ≤ min (totals cells).1 (totals cells).2 := by
  induction cells with
  | nil => simp [minorities]
  | cons x xs ih =>
    simp only [totals,minorities]
    split <;> simp only <;> omega

theorem attained (cells : List Cell) :
    (totals (cells.map align)).2 = minorities cells ∧
    (totals (cells.map align)).2 ≤ (totals (cells.map align)).1 := by
  induction cells with
  | nil => simp [totals,minorities]
  | cons x xs ih =>
    simp only [List.map_cons,totals,minorities,align,decide_eq_true_eq]
    split <;> simp only <;> omega

theorem best_polarity (cells : List Cell) :
    min (totals (cells.map align)).1 (totals (cells.map align)).2 ≤ min (totals cells).1 (totals cells).2 := by
  have h := attained cells
  have le := lower_bound cells
  omega

def slot (n : Nat) (d : Bound) := if n = 1 ∧ d ≠ .small then 2 else n

theorem selected_assignment :
    [slot 0 .small, slot 1 .small, slot 1 .unknown, slot 1 .large,
     slot 2 .small, slot 2 .unknown, slot 2 .large] = [0,1,2,2,2,2,2] := by decide

theorem valid_context (n : Nat) (d : Bound) (legal : n ≤ 2) : slot n d ≤ 2 := by
  unfold slot
  split <;> omega

/-- Magnitudes have not yet been inverted inside the current group. For a
    regular nonzero the first-pass decoder buffer contains |1 + gt1 + parity|. -/
def partialValue (a : Nat) (g p : Bool) := if a = 0 then 0 else 1+g.toNat+p.toNat
def occupied (a b : Nat) := (if a=0 then 0 else 1) + (if b=0 then 0 else 1)

theorem same_slot (left up : Nat) (g₀ p₀ g₁ p₁ : Bool) (d : Bound) :
    slot (occupied (partialValue left g₀ p₀) (partialValue up g₁ p₁)) d =
    slot (occupied left up) d := by
  have present (a : Nat) (g p : Bool) : partialValue a g p = 0 ↔ a = 0 := by
    unfold partialValue
    split <;> omega
  simp only [occupied,present]

abbrev Bank := Nat → Model
def advance (s : Bank) (index : Nat) (b : Bool) : Bank :=
  fun j => if j = index then step (s j) b else s j

theorem bank_synchrony (left up : Nat) (g₀ p₀ g₁ p₁ : Bool) (d : Bound) (s : Bank) (g : Bool) :
    let sent := flip d g
    let actual := slot (occupied left up) d
    let decoded := slot (occupied (partialValue left g₀ p₀) (partialValue up g₁ p₁)) d
    advance s actual sent = advance s decoded sent ∧ flip d sent = g := by
  simp only [same_slot,involution,and_self]

end TSPred.R17.Partition
