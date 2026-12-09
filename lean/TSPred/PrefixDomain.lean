module
public import TSPred.BinaryMagnitude
import Mathlib.Tactic.SplitIfs

@[expose] public section
namespace TSPred.R17

theorem rank_bounded (h a maximum : Nat) (hp : h ≤ maximum) (ha : a ≤ maximum) :
    encodeLevel h a ≤ maximum := by
  unfold encodeLevel
  split_ifs <;> omega

def signedRestore (cut h : Nat) (x : Int) (label : Bound) : Int :=
  let a := restored cut h x.natAbs label
  if x < 0 then -(a : Int) else a

theorem restore_signed (cut h : Nat) (x : Int) (label : Bound)
    (valid : cut = 0 ∨ cut = 2 ∨ cut = 10) : signedRestore cut h x label = x := by
  simp only [signedRestore,bypass_zero_regular _ _ _ _ valid]
  split <;> omega

theorem machine_rank (x : Int) (h : Nat) (source : -32768 ≤ x ∧ x ≤ 32767) (bound : h ≤ 32768) :
    encodeLevel h x.natAbs ≤ 32768 := rank_bounded _ _ _ bound (by omega)

theorem slot_bounded (x y gw gh : Nat) (w : 0 < gw) (h : 0 < gh) (size : gw*gh ≤ 16) :
    (y % gh)*gw + x % gw < 16 := by
  have row : y % gh + 1 ≤ gh := Nat.mod_lt y h
  have col := Nat.mod_lt x w
  have r := Nat.mul_le_mul_right gw row
  rw [Nat.add_mul,Nat.one_mul,Nat.mul_comm gh gw] at r
  omega

/-- Both debits use the recovered rank, including last-position significance
    inference and the parity decision in the first pass. -/
theorem same_charge (m cut : Nat) (d : Bound) (last seen : Bool)
    (positive : 0 < m) (regular : cut = 2 ∨ cut = 10) :
    let k := readRank d (pack cut d m)
    R16.passOneBins k last seen = R16.passOneBins m last seen ∧
    min 4 (k/2) = min 4 (m/2) := by
  simp [read_pack cut m d regular positive]

end TSPred.R17
