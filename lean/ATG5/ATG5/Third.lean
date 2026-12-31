module

public import ATG5.Arithmetic
public import Mathlib.Data.Nat.Choose.Central

/-! Finite two-sided comparison for the distributions of I.4.
No asymptotic estimates, transcendental functions or probability axioms. -/
public section
namespace ATG5
open Finset
noncomputable section

def central (m : ℕ) : ℝ := (Nat.centralBinom m : ℝ)

theorem central_square (m : ℕ) :
    ((m:ℝ)+1)*(central m)^2 ≤ (4^m:ℝ)^2 ∧
    (4^m:ℝ)^2 ≤ (4*(m:ℝ)+1)*(central m)^2 := by
  induction m with
  | zero => simp [central]
  | succ m ih =>
    have hrec : ((m:ℝ)+1)*central (m+1) = 2*(2*(m:ℝ)+1)*central m := by
      unfold central
      exact_mod_cast Nat.succ_mul_centralBinom_succ m
    have hp : 0 < ((m:ℝ)+1)^2 := by positivity
    rw [Nat.cast_succ, pow_succ]
    constructor
    · apply le_of_mul_le_mul_left _ hp
      calc
        _ = ((m:ℝ)+1+1)*(((m:ℝ)+1)*central (m+1))^2 := by ring
        _ = ((m:ℝ)+1+1)*(2*(2*(m:ℝ)+1)*central m)^2 := by rw [hrec]
        _ ≤ ((m:ℝ)+1)^2*16*(((m:ℝ)+1)*central m^2) := by
          have h : 0 ≤ (12*(m:ℝ)+8)*central m^2 := by positivity
          linarith
        _ ≤ ((m:ℝ)+1)^2*16*(4^m:ℝ)^2 :=
          mul_le_mul_of_nonneg_left ih.1 (by positivity)
        _ = _ := by ring
    · apply le_of_mul_le_mul_left _ hp
      calc
        _ = ((m:ℝ)+1)^2*16*(4^m:ℝ)^2 := by ring
        _ ≤ ((m:ℝ)+1)^2*16*((4*(m:ℝ)+1)*central m^2) :=
          mul_le_mul_of_nonneg_left ih.2 (by positivity)
        _ ≤ (4*((m:ℝ)+1)+1)*(2*(2*(m:ℝ)+1)*central m)^2 := by
          linarith [sq_nonneg (central m)]
        _ = (4*((m:ℝ)+1)+1)*(((m:ℝ)+1)*central (m+1))^2 := by rw [hrec]
        _ = _ := by ring

def halfSum (m : ℕ) (r : ℝ) : ℝ :=
  (∑ j ∈ range m, (Nat.choose (2*m) j : ℝ)*r^j) + central m * r^m / 2

theorem halfSum_bounds (m : ℕ) (r : ℝ) (hr : 4/3 ≤ r) :
    central m * r^m / 2 ≤ halfSum m r ∧ halfSum m r ≤ 4*central m*r^m := by
  have hrp : 0 < r := by linarith
  have hcp : 0 ≤ central m := by unfold central; positivity
  have hgeom : (∑ j ∈ range m, r^j) ≤ 3*r^m := by
    have h : 0 ≤ ∑ j ∈ range m, r^j := sum_nonneg fun _ _ => by positivity
    have he := geom_sum_mul r m
    nlinarith
  have hsum : (∑ j ∈ range m, (Nat.choose (2*m) j : ℝ)*r^j) ≤
      central m * (∑ j ∈ range m, r^j) := by
    rw [mul_sum]
    refine sum_le_sum fun j _ => mul_le_mul_of_nonneg_right ?_ (by positivity)
    unfold central
    exact_mod_cast Nat.choose_le_centralBinom j m
  unfold halfSum
  constructor
  · exact le_add_of_nonneg_left (sum_nonneg fun _ _ => by positivity)
  · linarith [mul_le_mul_of_nonneg_left hgeom hcp,
      show 0 ≤ central m * r^m by positivity]

/-- If the two costs in bits are K_A and K_B, write
a = 2^K_A, b = 2^(2*K_B). Then 2^(4*(K_B-K_A)) = b²/a⁴.
These bounds prove both directions of the coefficient 1/4. -/
theorem fourth_gap (m : ℕ) :
    let a := halfSum m (Real.sqrt 2)
    let b := 4^m * halfSum m 2
    ((m:ℝ)+1)*a^4 ≤ 1024*b^2 ∧
    b^2 ≤ 256*(4*(m:ℝ)+1)*a^4 := by
  let r := Real.sqrt 2
  have hr : 0 < r := by unfold r; positivity
  have hr2 : r^2=2 := Real.sq_sqrt (by norm_num)
  have hrm : (r^m)^2 = 2^m := by rw [← pow_mul, Nat.mul_comm, pow_mul,hr2]
  have hcp : 0 < central m := by
    unfold central
    exact_mod_cast Nat.centralBinom_pos m
  have A := halfSum_bounds m r (by nlinarith)
  have B := halfSum_bounds m 2 (by norm_num)
  have C := central_square m
  have Am : 0 ≤ halfSum m r := le_trans (by positivity) A.1
  have Bm : 0 ≤ halfSum m 2 := le_trans (by positivity) B.1
  change ((m:ℝ)+1)*(halfSum m r)^4 ≤ 1024*((4:ℝ)^m*halfSum m 2)^2 ∧
    ((4:ℝ)^m*halfSum m 2)^2 ≤ 256*(4*(m:ℝ)+1)*(halfSum m r)^4
  constructor
  · calc
      _ ≤ ((m:ℝ)+1)*(4*central m*r^m)^4 :=
        mul_le_mul_of_nonneg_left (pow_le_pow_left₀ Am A.2 4) (by positivity)
      _ = 256*((m+1:ℝ)*central m^2)*central m^2*((r^m)^2)^2 := by ring
      _ = 256*((m+1:ℝ)*central m^2)*central m^2*(2^m)^2 := by rw [hrm]
      _ ≤ 256*((4:ℝ)^m)^2*central m^2*(2^m)^2 := by
        gcongr; exact C.1
      _ = 1024*((4:ℝ)^m*(central m*2^m/2))^2 := by ring
      _ ≤ _ := by gcongr; exact B.1
  · calc
      _ ≤ ((4:ℝ)^m*(4*central m*2^m))^2 := by gcongr; exact B.2
      _ = 16*((4:ℝ)^m)^2*central m^2*(2^m)^2 := by ring
      _ ≤ 16*((4*(m:ℝ)+1)*central m^2)*central m^2*(2^m)^2 := by gcongr; exact C.2
      _ = 16*((4*(m:ℝ)+1)*central m^2)*central m^2*((r^m)^2)^2 := by rw [hrm]
      _ = 256*(4*(m:ℝ)+1)*(central m*r^m/2)^4 := by ring
      _ ≤ _ := by gcongr; exact A.1

end
end ATG5
