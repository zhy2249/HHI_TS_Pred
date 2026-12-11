module
public import TSPred.RateTree
public import TSPred.SparseDC
/-! R36: common residual over dyadic spatial regions instead of one address per TU.
    Geometry is known before decoding the PH. Regions exactly tile the sample plane. -/
@[expose] public section
namespace TSPred.RegionDC

def cells (length unit : Nat) := (length+unit-1)/unit

def halfExtent (length unit : Nat) := (cells length unit / 2)*unit

theorem proper_partition {n u : Nat} (uPos : 0<u) (split : 2≤cells n u) :
    0<halfExtent n u ∧ halfExtent n u<n := by
  let c:=cells n u
  have halfPos : 0<c/2 := by change 2≤c at split;omega
  have hlt : c/2<c := by change 2≤c at split;omega
  have hm := Nat.mul_le_mul_right u (by omega : c/2+1≤c)
  have hc : c*u≤n+u-1 := Nat.div_mul_le_self ..
  change 0<c/2*u ∧ c/2*u<n
  constructor
  · exact Nat.mul_pos halfPos uPos
  · rw [Nat.add_mul] at hm
    omega

/-- The split is charged at its real node; children always cover disjoint sets.
    The inactive picture remains a separate one-bit choice. -/
theorem binary_node (zero nonzero splitBits l r : Int) :
    min (min zero nonzero) (splitBits+l+r) ≤ zero ∧
    min (min zero nonzero) (splitBits+l+r) ≤ nonzero ∧
    min (min zero nonzero) (splitBits+l+r) ≤ splitBits+l+r := by omega

/-- Two regions with opposite residual biases can cancel in a shared coefficient.
    The finite-source least-squares loss for a common integer increment d. -/
def commonLoss (n e d : Int) := n*d*d-2*e*d

theorem merge_loss (n₁ n₂ e₁ e₂ d : Int) :
    commonLoss (n₁+n₂) (e₁+e₂) d = commonLoss n₁ e₁ d + commonLoss n₂ e₂ d := by
  unfold commonLoss;grind
end TSPred.RegionDC
