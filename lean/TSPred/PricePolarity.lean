module
public import TSPred.BinaryMagnitude
import Mathlib.Tactic.SplitIfs

@[expose] public section
namespace TSPred.R17.PricePolarity

def swap (d : Bound) (p : Nat × Nat) : Bool :=
  match d with
  | .small => decide (p.1 > p.2)
  | .large => decide (p.2 > p.1)
  | .unknown => false

/-- z,o are nonnegative masses for raw gt1 = zero, one. Under a fixed
    pair of Q15 prices, normalization by z+o does not affect the choice. -/
def loss (z o : Nat) (p : Nat × Nat) (exchange : Bool) :=
  if exchange then z*p.2 + o*p.1 else z*p.1 + o*p.2

private theorem rearrange (a b x y : Nat) (ab : b ≤ a) (xy : y ≤ x) :
    a*y+b*x ≤ a*x+b*y := by
  obtain ⟨u,rfl⟩ := Nat.exists_eq_add_of_le ab
  obtain ⟨v,rfl⟩ := Nat.exists_eq_add_of_le xy
  simp only [Nat.add_mul,Nat.mul_add]
  omega

theorem small_optimal (z o : Nat) (p : Nat × Nat) (order : o ≤ z) (other : Bool) :
    loss z o p (swap .small p) ≤ loss z o p other := by
  by_cases h : p.1 > p.2
  · have le := rearrange z o p.1 p.2 order (by omega)
    cases other <;> simp [loss,swap,h]
    exact le
  · have le := rearrange z o p.2 p.1 order (by omega)
    cases other <;> simp [loss,swap,h]
    exact le

theorem large_optimal (z o : Nat) (p : Nat × Nat) (order : z ≤ o) (other : Bool) :
    loss z o p (swap .large p) ≤ loss z o p other := by
  by_cases h : p.2 > p.1
  · have le := rearrange o z p.2 p.1 order (by omega)
    cases other <;> simp [loss,swap,h]
    omega
  · have le := rearrange o z p.1 p.2 order (by omega)
    cases other <;> simp [loss,swap,h]
    omega

/-- Without a reliable majority, a strict price gap always has a witness
    for which exchanging labels costs more than the original labeling. -/
theorem no_unconditional_exchange (p : Nat × Nat) (ne : p.1 ≠ p.2) :
    ∃ z o : Nat, z+o=1 ∧ loss z o p (swap .unknown p) < loss z o p true := by
  rcases Nat.lt_or_gt_of_ne ne with h | h
  · exact ⟨1,0,rfl,by simpa [loss,swap] using h⟩
  · exact ⟨0,1,rfl,by simpa [loss,swap] using h⟩

def polarity (d : Bound) (p : Nat × Nat) : Bound :=
  if swap d p then .large else .small

theorem inverse (d : Bound) (p : Nat × Nat) (g : Bool) :
    flip (polarity d p) (flip (polarity d p) g) = g := involution _ _

/-- Only the emitted bit depends on the pre-bin price pair. The class stored
    in the spatial prefix comes from the recovered semantic flag and the true
    incoming bound, even when the chosen label is its opposite. -/
theorem synchronized (h a cut : Nat) (d : Bound) (p : Nat × Nat)
    (pos : 0 < a) (ok : Holds d h) (reg : cut = 2 ∨ cut = 10) :
    let m := encodeLevel h a
    let code := pack cut (polarity d p) m
    let g := flip (polarity d p) code.error
    g = gt m ∧ accept d g code.par = accept d (gt m) (parity m) ∧
    Holds (accept d g code.par) a ∧ decodeLevel h (readRank (polarity d p) code) = a := by
  have positive : 0 < encodeLevel h a := by unfold encodeLevel; split_ifs <;> omega
  have good := advance_sound d h _ ok positive
  rw [decode_encode] at good
  simp only [read_pack _ _ _ reg positive,decode_encode]
  simp [pack,involution,good]

end TSPred.R17.PricePolarity
