module

public import Mathlib.Analysis.SpecialFunctions.Log.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Positivity
public import Mathlib.Tactic.NormNum

/-! Finite arithmetic parts of B4.  All norms here are squared real norms.
No probabilistic axioms.  Counting measure is used instead of expectation. -/
public section
namespace ATG5
open Finset
noncomputable section

theorem advantage_bounds (a v δ grid : ℝ)
    (hgrid : 0 < grid) (ha : grid ≤ a) (hv : a^2 ≤ v)
    (he : δ = 2*a - v) (hd : 0 < δ) :
    a < 2 ∧ v/a^2 ≤ 1/δ ∧ v/a^2 ≤ 2/grid := by
  have hpos : 0 < a := lt_of_lt_of_le hgrid ha
  refine ⟨?_, ?_, ?_⟩
  · by_contra! h
    nlinarith
  · rw [div_le_div_iff₀ (by positivity) hd]
    nlinarith [sq_nonneg (a-δ)]
  · rw [div_le_div_iff₀ (by positivity) hgrid]
    nlinarith [mul_le_mul_of_nonneg_left ha hpos.le, mul_pos hd hgrid]

theorem budget (b q h K ℓ : ℕ) (hq : b+1+2*h < q)
    (hK : K = min (ℓ+1) (b+1) + h) :
    1 ≤ q-h-K ∧ (b+h+K)+(q-h-K) = b+q ∧
    b+h+K ≤ 2*b+1+2*h ∧ K ≤ ℓ+1+h := by omega

/-- The output labels can be merged by an arbitrary map, including a suffix
projection. Orthogonality before merging suffices. -/
theorem contraction_energy {Ω U V : Type*} [Fintype Ω] [Fintype U] [Fintype V]
    [DecidableEq V] (σ : Ω → U → ℝ) (π : U → V) (x : U → ℝ)
    (orth : ∀ a b, a ≠ b → ∑ ω, σ ω a * σ ω b = 0)
    (diag : ∀ a, ∑ ω, σ ω a * σ ω a = (Fintype.card Ω : ℝ)) :
    (∑ ω, ∑ v, (∑ a, if π a = v then σ ω a * x a else 0)^2)
      = (Fintype.card Ω : ℝ) * ∑ a, (x a)^2 := by
  classical
  have one (v : V) :
      (∑ ω, (∑ a, if π a = v then σ ω a * x a else 0)^2) =
      ∑ a, if π a = v then (Fintype.card Ω : ℝ) * (x a)^2 else 0 := by
    simp only [sq, sum_mul, mul_sum]
    rw [sum_comm]
    refine sum_congr rfl fun a _ => ?_
    rw [sum_comm, sum_eq_single a]
    · by_cases ha : π a = v
      · simp only [ha, ↓reduceIte]
        rw [← diag a, sum_mul]
        exact sum_congr rfl fun ω _ => by ring
      · simp [ha]
    · intro b _ hb
      by_cases ha : π a = v
      · by_cases h : π b = v
        · simp only [ha, h, ↓reduceIte]
          calc
            _ = (∑ ω, σ ω a * σ ω b) * (x a*x b) := by
              rw [sum_mul]; exact sum_congr rfl fun ω _ => by ring
            _ = 0 := by rw [orth _ _ (Ne.symm hb), zero_mul]
        · simp [h]
      · simp [ha]
    · simp
  rw [sum_comm]
  simp_rw [one]
  rw [sum_comm, mul_sum]
  exact sum_congr rfl fun a _ => by simp

/-- Orthogonality of product signs on the full sign cube. The proof flips
one independent coordinate. Repeated labels on other legs are allowed. -/
def signAt {I : Type*} (ω : I → Bool) (j : I) : ℝ := if ω j then -1 else 1

def character {I L : Type*} [Fintype L] (ω : (L × I) → Bool) (u : L → I) : ℝ :=
  ∏ l, signAt ω (l,u l)

theorem signs_orthogonal {I L : Type*} [Fintype I] [Fintype L]
    [DecidableEq I] [DecidableEq L] (u v : L → I) (h : u ≠ v) :
    (∑ ω : (L × I) → Bool, character ω u * character ω v) = 0 := by
  obtain ⟨l, hl⟩ : ∃ l, u l ≠ v l := Function.ne_iff.mp h
  let flip : ((L × I) → Bool) → ((L × I) → Bool) :=
    fun ω j => if j = (l, u l) then !(ω j) else ω j
  have inv : Function.Involutive flip := by
    intro ω
    funext j
    by_cases hj : j = (l,u l) <;> simp [flip,hj]
  have neg (ω) : character (flip ω) u = - character ω u := by
    unfold character
    rw [← mul_prod_erase _ _ (mem_univ l), ← mul_prod_erase _ (fun i => signAt ω (i,u i)) (mem_univ l)]
    have e : signAt (flip ω) (l,u l) = - signAt ω (l,u l) := by
      cases he : ω (l,u l) <;> simp [flip, signAt, he]
    rw [e, neg_mul]
    congr 2
    exact prod_congr rfl fun j hj => by simp [signAt, flip,(mem_erase.mp hj).1]
  have pos (ω) : character (flip ω) v = character ω v := by
    apply prod_congr rfl
    intro j _
    by_cases hj : j = l
    · subst j; simp [signAt,flip,Ne.symm hl]
    · simp [signAt,flip,hj]
  let f := fun ω => character ω u * character ω v
  have e : ∑ ω, f ω = ∑ ω, -f ω :=
    Fintype.sum_bijective flip inv.bijective _ _ (fun ω => by simp [f,neg,pos])
  rw [sum_neg_distrib] at e
  change ∑ ω, f ω = 0
  linarith

/-- Clipping is equivalent to imposing every suffix inequality, including
the empty suffix. This is the step that prevents a full-span penalty. -/
def suffix (w v : ℕ → ℝ) (s : ℝ) (n j : ℕ) : ℝ :=
  ∑ i ∈ Ico j n, w i * (v i - s)

theorem clip_iff (w v : ℕ → ℝ) (s R : ℝ) (n : ℕ)
    (hw : ∀ i < n, 0 ≤ w i) (hv : Monotone v) :
    (∑ i ∈ range n, w i * max (v i - s) 0) ≤ R ↔
      ∀ j ≤ n, suffix w v s n j ≤ R := by
  let f := fun i => w i * max (v i - s) 0
  constructor
  · intro h j hj
    apply le_trans _ h
    rw [← sum_range_add_sum_Ico f hj]
    refine le_add_of_nonneg_of_le (sum_nonneg fun i hi =>
      mul_nonneg (hw i (lt_of_lt_of_le (mem_range.mp hi) hj)) (le_max_right _ _)) ?_
    exact sum_le_sum fun i hi =>
      mul_le_mul_of_nonneg_left (le_max_left _ _) (hw i (mem_Ico.mp hi).2)
  · intro h
    have hex : ∃ j, j = n ∨ s ≤ v j := ⟨n, .inl rfl⟩
    let j := Nat.find hex
    have hj : j ≤ n := Nat.find_min' hex (Or.inl rfl)
    have zero : ∑ i ∈ range j, f i = 0 := by
      apply sum_eq_zero
      intro i hi
      have hvs : v i < s :=
        lt_of_not_ge fun he => (not_le_of_gt (mem_range.mp hi)) (Nat.find_min' hex (Or.inr he))
      simp [f, max_eq_right (sub_nonpos.mpr hvs.le)]
    rw [← sum_range_add_sum_Ico f hj, zero, zero_add]
    refine le_trans (le_of_eq ?_) (h j hj)
    apply sum_congr rfl
    intro i hi
    obtain ⟨hji,hin⟩ := mem_Ico.mp hi
    have ht : s ≤ v i := by
      rcases (show j = n ∨ s ≤ v j from Nat.find_spec hex) with he|he
      · omega
      · exact he.trans (hv hji)
    simp [f,max_eq_left (sub_nonneg.mpr ht)]

end
end ATG5
