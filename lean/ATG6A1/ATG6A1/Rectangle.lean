module
public import ATG6A1.Prices

/-! Layer-cake argument in S8.1. The rank input is its elementary minor
consequence: a principal triangular submatrix with unit diagonal has
order at most the rank bound. Entries and weights are arbitrary here. -/
public section
namespace ATG6A1
open Finset

section Rect
variable {I : Type*} [Fintype I] [LinearOrder I]

theorem heavy_errors (a b : I → ℕ) (E : I → I → Bool) (M threshold : ℕ)
    (ha : Monotone a)
    (minor : ∀ S : Finset I, (∀ i ∈ S, ∀ j ∈ S, j ≤ i → E i j = false) → S.card ≤ M) :
    #{i | threshold < a i * b i} - M ≤
      ∑ i, ∑ j, if E i j = true ∧ threshold < a i * b j then (1:ℕ) else 0 := by
  classical
  let S := univ.filter (fun i : I => threshold < a i*b i)
  let bad := fun i => ∃ j ∈ S, j ≤ i ∧ E i j = true
  have small : (S.filter (fun i => ¬bad i)).card ≤ M := by
    refine minor _ fun i hi j hj le => ?_
    have h := (mem_filter.mp hi).2
    by_contra he
    exact h ⟨j,(mem_filter.mp hj).1,le,by cases e : E i j <;> simp_all⟩
  have del : S.card - M ≤ (S.filter bad).card := by
    have h := card_filter_add_card_filter_not (s := S) bad
    omega
  refine le_trans del ?_
  rw [card_filter]
  apply le_trans (b := ∑ i ∈ S, ∑ j, if E i j = true ∧ threshold < a i * b j then (1:ℕ) else 0)
  · refine sum_le_sum fun i _ => ?_
    split
    · rename_i h
      obtain ⟨j,hj,le,err⟩ := h
      have hj' : threshold < a i*b j :=
        lt_of_lt_of_le (mem_filter.mp hj).2 (Nat.mul_le_mul_right _ (ha le))
      exact le_trans (by simp [err,hj'] : 1 ≤
        (if E i j = true ∧ threshold < a i*b j then (1:ℕ) else 0))
        (single_le_sum (f := fun j => if E i j = true ∧ threshold < a i * b j then (1:ℕ) else 0)
          (fun _ _ => Nat.zero_le _) (mem_univ j))
    · exact Nat.zero_le _
  · exact sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun _ _ _ => Nat.zero_le _)

theorem layer_count (n x : ℕ) (hx : x ≤ n) :
    (∑ t ∈ range n, if t < x then (1:ℕ) else 0) = x := by
  rw [← sum_filter]
  have e : (range n).filter (fun t => t < x) = range x := by
    ext i
    simp only [mem_filter,mem_range]
    omega
  rw [e]
  simp

theorem rectangle_price (a b : I → ℕ) (E : I → I → Bool) (M maxWeight : ℕ)
    (ha : Monotone a) (bound : ∀ i j, a i*b j ≤ maxWeight)
    (minor : ∀ S : Finset I, (∀ i ∈ S, ∀ j ∈ S, j ≤ i → E i j = false) → S.card ≤ M) :
    (∑ t ∈ range maxWeight, (#{i | t < a i * b i} - M)) ≤
      ∑ i, ∑ j, if E i j = true then a i * b j else 0 := by
  apply le_trans (sum_le_sum (fun t _ => heavy_errors a b E M t ha minor))
  rw [sum_comm]
  apply sum_le_sum
  intro i _
  rw [sum_comm]
  refine sum_le_sum fun j _ => ?_
  cases h : E i j with
  | false => simp
  | true => simp [layer_count maxWeight (a i*b j) (bound i j)]

end Rect
end ATG6A1
