module
public import ATG7A1.Flags
/-! Integer packet allocation, posterior merge and real/integer separation. -/
public section
namespace ATG7A1
open Finset
noncomputable section

/-- The start of interval i in its own dyadic grid. -/
def start (k w : ℕ → ℕ) (i : ℕ) :=
  ∑ j ∈ range i, w j * 2^(k i - k j)

def packed (k w : ℕ → ℕ) (D n : ℕ) :=
  ∑ j ∈ range n, w j * 2^(D - k j)

theorem scaled_start (k w : ℕ → ℕ) (i D : ℕ)
    (order : Monotone k) (h : k i ≤ D) :
    start k w i * 2^(D-k i) = packed k w D i := by
  unfold start packed
  rw [sum_mul]
  refine sum_congr rfl fun j hj => ?_
  have h1 := order (mem_range.mp hj).le
  rw [mul_assoc,←pow_add,show k i-k j+(D-k i)=D-k j by omega]

theorem scaled_end (k w : ℕ → ℕ) (i D : ℕ)
    (order : Monotone k) (h : k i ≤ D) :
    (start k w i + w i) * 2^(D-k i) = packed k w D (i+1) := by
  rw [Nat.add_mul,scaled_start k w i D order h]
  unfold packed
  rw [sum_range_succ]

theorem pack_mono (k w : ℕ → ℕ) (D : ℕ) : Monotone (packed k w D) := by
  apply monotone_nat_of_le_succ
  intro i
  unfold packed
  rw [sum_range_succ]
  omega

/-- K1. A single construction realizes all half-open intervals without
overlap and within capacity, with no condition on the individual widths. -/
theorem packet (k w : ℕ → ℕ) (v D n : ℕ)
    (order : Monotone k) (h : ∀ i < n, k i ≤ D)
    (bound : packed k w D n ≤ v*2^D) :
    (∀ i < n, (start k w i + w i) * 2^(D-k i) ≤ v * 2^D) ∧
    (∀ i j, i < j → j < n →
       (start k w i + w i) * 2^(D-k i) ≤ start k w j * 2^(D-k j)) := by
  constructor
  · intro i hi
    rw [scaled_end k w i D order (h i hi)]
    exact (pack_mono k w D hi).trans bound
  · intro i j hij hj
    rw [scaled_end k w i D order (h i (by omega)),scaled_start k w j D order (h j hj)]
    exact pack_mono k w D hij

theorem single_no_gain (k₁ k₂ v D : ℕ) (hv : 0 < v)
    (b : v*2^(D-k₁)+v*2^(D-k₂) ≤ v*2^D) :
    1 ≤ k₁ ∧ 1 ≤ k₂ := by
  have e : 0 < v*2^(D-k₁) := by positivity
  have f : 0 < v*2^(D-k₂) := by positivity
  constructor
  · by_contra! hl
    have z : k₁=0 := by omega
    rw [z,Nat.sub_zero] at b
    omega
  · by_contra! hl
    have z : k₂=0 := by omega
    rw [z,Nat.sub_zero] at b
    omega

/-- Expected utility remains strictly positive after the worst possible
change in terminal padding. Numerical constants are exact rationals. -/
theorem pair_positive (n : ℕ) (hn : 23 ≤ n) (p q : ℝ)
    (hp : 0 ≤ p) (hq : q ≤ 7) :
    0 < ((n:ℝ)*(2-27/16)+p-q) := by
  have h : (23:ℝ) ≤ n := by exact_mod_cast hn
  linarith

theorem no_free_gain {I : Type*} [Fintype I] (old new : I → ℝ)
    (h : ∀ i, old i ≤ new i) (cap : ∑ i, new i ≤ ∑ i, old i) :
    ∀ i, old i = new i := by
  intro i
  by_contra hn
  have t : ∑ i, old i < ∑ i, new i :=
    sum_lt_sum (fun j _ => h j) ⟨i,mem_univ i,lt_of_le_of_ne (h i) hn⟩
  exact (not_lt_of_ge cap) t

/-- Equality in the finite decision price bound is equivalent to the
common table being optimal on every positive-mass subpopulation. -/
theorem common_row {I : Type*} [Fintype I] (p best common : I → ℝ)
    (hp : ∀ i, 0 ≤ p i) (h : ∀ i, common i ≤ best i) :
    (∑ i, p i * best i) = (∑ i, p i * common i) ↔
    ∀ i, 0 < p i → common i = best i := by
  constructor
  · intro hsum i hpi
    by_contra hn
    have t : (∑ i, p i * common i) < (∑ i, p i * best i) :=
      sum_lt_sum (fun j _ => mul_le_mul_of_nonneg_left (h j) (hp j))
        ⟨i,mem_univ _,mul_lt_mul_of_pos_left (lt_of_le_of_ne (h i) hn) hpi⟩
    linarith
  · intro he
    apply sum_congr rfl
    intro i _
    rcases (hp i).eq_or_lt with e|e
    · simp [←e]
    · rw [he i e]

end
end ATG7A1
