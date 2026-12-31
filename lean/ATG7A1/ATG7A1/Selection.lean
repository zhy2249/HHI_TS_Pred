module
public import ATG7A1.Flags
/-! Common thresholds, the Walsh energy bound and the separation example. -/
@[expose] public section
namespace ATG7A1
open Finset
noncomputable section

/-- A single threshold across all times.  If each prefix of an ordered
list admits a simultaneous greedy basis, the total occupancy is
exactly the maximum weighted independent-set price. -/
theorem threshold_max {A : Type*} [DecidableEq A] (r : A → ℕ) (B : Finset A)
    (family : Finset (Finset A)) (N : ℕ) (hB : B ∈ family)
    (cap : ∀ U ∈ family, ∀ i ∈ U, r i ≤ N)
    (greedy : ∀ U ∈ family, ∀ t < N,
      #(U.filter (fun i => t < r i)) ≤ #(B.filter (fun i => t < r i))) :
    (∑ t ∈ range N, #(B.filter (fun i => t < r i))) = ∑ i ∈ B, r i ∧
    ∀ U ∈ family, ∑ i ∈ U, r i ≤ ∑ i ∈ B, r i := by
  have count (U : Finset A) (hU : U ∈ family) :
      (∑ t ∈ range N, #(U.filter (fun i => t < r i))) = ∑ i ∈ U, r i := by
    simp only [card_filter]
    rw [sum_comm]
    refine sum_congr rfl fun i hi => ?_
    rw [← sum_filter]
    have e : (range N).filter (fun t => t < r i) = range (r i) := by
      ext j
      simp only [mem_filter,mem_range]
      have h := cap U hU i hi
      omega
    rw [e]; simp
  refine ⟨count B hB,?_⟩
  intro U hU
  rw [← count U hU, ← count B hB]
  exact sum_le_sum fun t ht => greedy U hU t (mem_range.mp ht)

/-- Under character orthogonality, squaring sums on a cell kills every
off-diagonal pair. This identity is independent of the form of the cell. -/
theorem cell_energy {X D : Type*} [Fintype D]
    (χ : D → X → ℝ) (N : ℝ)
    (orth : ∀ x y, x ≠ y → ∑ v, χ v x * χ v y = 0)
    (norm : ∀ x, ∑ v, χ v x * χ v x = N) (A : Finset X) :
    (∑ v, (∑ x ∈ A, χ v x)^2) = (A.card:ℝ)*N := by
  classical
  simp only [sq,sum_mul,mul_sum]
  rw [sum_comm]
  calc
    _ = ∑ _x ∈ A, N := by
      refine sum_congr rfl fun x hx => ?_
      rw [sum_comm,sum_eq_single x]
      · exact norm x
      · exact fun y _ hy => orth y x hy
      · exact fun h => (h hx).elim
    _ = _ := by simp

theorem normalized_energy {X D : Type*} [Fintype D]
    (χ : D → X → ℝ) (N : ℝ) (hN : 0 < N)
    (orth : ∀ x y, x ≠ y → ∑ v, χ v x * χ v y = 0)
    (norm : ∀ x, ∑ v, χ v x * χ v x = N) (A : Finset X)
    (hne : A.Nonempty) :
    (∑ v, ((A.card:ℝ)/N)*((∑ x ∈ A, χ v x)/(A.card:ℝ))^2) = 1 := by
  have hp : (0:ℝ)<A.card := by exact_mod_cast card_pos.mpr hne
  simp only [div_eq_mul_inv,mul_pow]
  rw [←mul_sum,←sum_mul,cell_energy χ N orth norm]
  field_simp

/-- One cell contributes one unit of energy, including the constant
character. The nonconstant directions together cost at most K - 1. -/
theorem nonlinear_cap {I D : Type*} [Fintype I] [Fintype D] [DecidableEq D]
    (e : I → D → ℝ) (z : D) (paid : D → ℝ)
    (h1 : ∀ i, ∑ v, e i v = 1)
    (h2 : ∑ i, e i z = 1)
    (h3 : ∀ v, v ≠ z → paid v ≤ ∑ i, e i v) :
    ∑ v ∈ univ.erase z, paid v ≤ (Fintype.card I:ℝ)-1 := by
  refine le_trans (sum_le_sum fun v hv => h3 v (mem_erase.mp hv).1) ?_
  have all : ∑ v, ∑ i, e i v = (Fintype.card I:ℝ) := by
    rw [sum_comm];simp [h1]
  have h := add_sum_erase univ (fun v => ∑ i, e i v) (mem_univ z)
  rw [all,h2] at h
  linarith

theorem mask_floor {I : Type*} [Fintype I]
    (available best ratio : ℝ) (w : I → ℝ) (v : I → ℝ)
    (hw : ∀ i, 0 ≤ w i) (hws : ∑ i, w i = 1)
    (hv : ∀ i, v i ≤ best) (ha : ratio*available ≤ ∑ i, w i*v i) :
    ratio*available ≤ best := by
  calc
    _ ≤ _ := ha
    _ ≤ ∑ i, w i * best := sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hv i) (hw i)
    _ = best := by rw [← sum_mul,hws,one_mul]

/-- If ordered endpoints choose the same action, an intermediate
posterior cannot beat that action strictly. -/
def line (a b p : ℝ) := (1-p)*a+p*b
theorem ordered_cell (a b c d x y t : ℝ)
    (hx : line a b x ≤ line c d x) (hy : line a b y ≤ line c d y)
    (hl : 0 ≤ t) (hh : t ≤ 1) :
    line a b ((1-t)*x+t*y) ≤ line c d ((1-t)*x+t*y) := by
  unfold line at *
  linarith [mul_le_mul_of_nonneg_left hx (sub_nonneg.mpr hh),
            mul_le_mul_of_nonneg_left hy hl]

theorem residual_mod (k n b : ℕ) (h : k ≤ n) :
    b % 2^n % 2^k = b % 2^k :=
  Nat.mod_mod_of_dvd _ (pow_dvd_pow 2 h)

theorem residual_test (q r w x b : ℕ) (hr : r < b) (hx : x < b) :
    q*b+r ≤ w*b+x ↔ q < w ∨ q=w ∧ r ≤ x := by
  rcases lt_trichotomy q w with h|h|h
  · have e := Nat.mul_le_mul_right b (show q+1 ≤ w by omega)
    rw [Nat.add_mul,one_mul] at e
    omega
  · subst q; omega
  · have e := Nat.mul_le_mul_right b (show w+1 ≤ q by omega)
    rw [Nat.add_mul,one_mul] at e
    omega

end
end ATG7A1
