module

public import ATG5.Comparison
/-! Finite convolution inequality of G1.  The weights of all slices in
one orientation are added separately; no independence is assumed. -/
public section
namespace ATG5
noncomputable section
open Finset

theorem regroup_bound {J L R : Type*} [Fintype J] [Fintype L] [Fintype R]
    [DecidableEq R] (key : J → L → R)
    (inj : ∀ l, Function.Injective (fun j => key j l))
    (cost : J → L → ℝ) (mass : L → ℝ) (factor : R → ℝ)
    (hm : ∀ l, 0 ≤ mass l) (hf : ∀ r, 0 ≤ factor r)
    (hc : ∀ j l, cost j l ≤ mass l * factor (key j l)) (r : R) :
    (∑ j, ∑ l, if key j l = r then cost j l else 0) ≤
      (∑ l, mass l) * factor r := by
  rw [sum_comm, sum_mul]
  apply sum_le_sum
  intro l _
  by_cases ex : ∃ j, key j l = r
  · obtain ⟨j,hj⟩ := ex
    rw [sum_eq_single j]
    · rw [ite_eq_left hj, ← hj]
      exact hc _ _
    · intro i _ hi
      exact ite_eq_right fun e => hi (inj l (e.trans hj.symm))
    · simp
  · push Not at ex
    simp only [ite_eq_right (ex _), sum_const_zero]
    exact mul_nonneg (hm l) (hf r)

/-- The first inequality of G1 over arbitrary finite index sets.  The
proof takes a shared minimum only after grouping equal displacements. -/
theorem convolution {J L R : Type*} [Fintype J] [Fintype L] [Fintype R]
    [DecidableEq R] (key : J → L → R)
    (inj : ∀ l, Function.Injective (fun j => key j l))
    (U V : L → ℝ) (A B : R → ℝ)
    (hu : ∀ l, 0 ≤ U l) (hv : ∀ l, 0 ≤ V l)
    (ha : ∀ r, 0 ≤ A r) (hb : ∀ r, 0 ≤ B r)
    (cover : ∀ j, 1 ≤ ∑ l, min (U l * A (key j l)) (V l * B (key j l))) :
    (Fintype.card J : ℝ) ≤
      ∑ r, min ((∑ l, U l) * A r) ((∑ l, V l) * B r) := by
  let c := fun j l => min (U l * A (key j l)) (V l * B (key j l))
  calc
    (Fintype.card J : ℝ) = ∑ _j : J, (1:ℝ) := by simp
    _ ≤ ∑ j, ∑ l, c j l := sum_le_sum fun j _ => cover j
    _ = ∑ r, ∑ j, ∑ l, if key j l = r then c j l else 0 := by
      rw [sum_comm (s := (univ : Finset R))]
      apply sum_congr rfl
      intro j _
      rw [sum_comm]
      simp
    _ ≤ _ := by
      refine sum_le_sum fun r _ => le_min ?_ ?_
      · exact regroup_bound key inj c U A hu ha (fun _ _ => min_le_left _ _) r
      · exact regroup_bound key inj c V B hv hb (fun _ _ => min_le_right _ _) r

/-- Apply the abstract inequality to columns minus early positions, with
the entire integer interval [-n,n] and both exponential factors. -/
theorem finite_block (n : ℕ) (U V : Fin (n+1) → ℝ) (q b : ℝ)
    (hu : ∀ l, 0 ≤ U l) (hv : ∀ l, 0 ≤ V l)
    (hq : 1 < q) (hb : 1 < b)
    (cover : ∀ j : Fin (n+1), 1 ≤ ∑ l : Fin (n+1),
      min (U l * q ^ ((l.val:ℤ)-j.val)) (V l * b ^ ((j.val:ℤ)-l.val))) :
    (n:ℝ)+1 ≤ ∑ r : Fin (2*n+1),
      min ((∑ l, U l) * q ^ ((r.val:ℤ)-n)) ((∑ l, V l) * b ^ ((n:ℤ)-r.val)) := by
  let key : Fin (n+1) → Fin (n+1) → Fin (2*n+1) :=
    fun j l => ⟨n+l.val-j.val, by omega⟩
  have inj : ∀ l, Function.Injective (fun j => key j l) := by
    intro l i j e
    have he := congrArg Fin.val e
    dsimp [key] at he
    exact Fin.ext (by omega)
  have hqp : 0 < q := by linarith
  have hbp : 0 < b := by linarith
  convert convolution key inj U V (fun r => q ^ ((r.val:ℤ)-n))
    (fun r => b ^ ((n:ℤ)-r.val)) hu hv (fun _ => by positivity)
    (fun _ => by positivity) ?_ using 1
  · simp
  · intro j
    refine le_trans (cover j) (le_of_eq (sum_congr rfl fun l _ => ?_))
    have e1 : ((key j l).val:ℤ)-n = (l.val:ℤ)-j.val := by dsimp [key]; omega
    have e2 : (n:ℤ)-(key j l).val = (j.val:ℤ)-l.val := by dsimp [key]; omega
    simp [e1,e2]

/-- A two-label witness for H4. If both products dominate 1/2, then
their geometric mean cannot be bounded by the arithmetic mean. -/
theorem no_simple_tensor (u v : ℝ) (hu : 0 ≤ u) (hv : 0 ≤ v)
    (hu' : u ≤ 1) (hv' : v ≤ 1)
    (h : 1/2 ≤ u*v) (g : 1/2 ≤ (1-u)*(1-v)) : False := by
  have e : 0 ≤ u*(1-v) := mul_nonneg hu (sub_nonneg.mpr hv')
  have f : 0 ≤ v*(1-u) := mul_nonneg hv (sub_nonneg.mpr hu')
  have e0 : u*(1-v) = 0 := by linarith
  rcases mul_eq_zero.mp e0 with e'|e'
  · rw [e', zero_mul] at h; norm_num at h
  · rw [e', mul_zero] at g; norm_num at g

end
end ATG5
