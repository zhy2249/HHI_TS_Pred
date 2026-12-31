module
public import ATG7A1.Flags
/-! Streaming width-one-bit invariants and marginal prices. -/
public section
namespace ATG7A1
open Finset
noncomputable section

def allowedSpin (x : ℝ) : Prop := x = -1 ∨ x = 1

/-- Bias and degree-one mass from an arbitrary truth table, in the
order (--),(-+),(+-),(++). Values are multiplied by four. -/
def mean4 (a b c d u : ℝ) := a+b+c+d+(c+d-a-b)*u
def mass4 (a b c d u w : ℝ) :=
  |c+d-a-b| * w + |b+d-a-c+(a+d-b-c)*u|

set_option maxHeartbeats 2000000 in
theorem all_gates (a b c d u w : ℝ) (ha : allowedSpin a) (hb : allowedSpin b)
    (hc : allowedSpin c) (hd : allowedSpin d)
    (hu : |u| ≤ 1) (hw : 3*w ≤ 4) (hp : 3*(w+|u|) ≤ 5) :
    3*mass4 a b c d u w ≤ 16 ∧
    3*(mass4 a b c d u w + |mean4 a b c d u|) ≤ 20 := by
  have hlo : -1 ≤ u := (abs_le.mp hu).1
  have hhi : u ≤ 1 := (abs_le.mp hu).2
  have hu1 : u ≤ |u| := le_abs_self u
  have hu2 : -u ≤ |u| := neg_le_abs u
  unfold mass4 mean4
  rcases ha with rfl|rfl <;> rcases hb with rfl|rfl <;>
    rcases hc with rfl|rfl <;> rcases hd with rfl|rfl <;>
    norm_num <;> constructor
  all_goals
    simp only [abs_eq_max_neg,max_def] at *
    split_ifs at * <;> linarith

theorem iteration (M W : ℕ → ℝ) (f : ℕ → Fin 4 → ℝ)
    (hf : ∀ i j, allowedSpin (f i j)) (hu : ∀ i, |M i| ≤ 1)
    (hw : W 0 = 0)
    (hb : ∀ i, 4*M (i+1) = mean4 (f i 0) (f i 1) (f i 2) (f i 3) (M i))
    (hd : ∀ i, 4*W (i+1) = mass4 (f i 0) (f i 1) (f i 2) (f i 3) (M i) (W i))
    (n : ℕ) : 3*W n ≤ 4 ∧ 3*(W n+|M n|) ≤ 5 := by
  induction n with
  | zero => constructor <;> linarith [hu 0]
  | succ n ih =>
    have h := all_gates _ _ _ _ _ _ (hf n 0) (hf n 1) (hf n 2) (hf n 3)
      (hu n) ih.1 ih.2
    rw [← hd n, ← hb n,abs_mul,abs_of_pos (by norm_num : (0:ℝ)<4)] at h
    constructor <;> linarith [h.1,h.2]

/-- A monotone marginal value selects latest optimal release times in
nonincreasing order. This works also with ties. -/
theorem release_order (u v : ℕ → ℝ) (m n N : ℕ)
    (inc : ∀ i j, i ≤ j → j ≤ N → v j-v i ≤ u j-u i)
    (hm : m ≤ N) (hn : n ≤ N)
    (last : ∀ j ≤ N, u m ≤ u j → j ≤ m)
    (opt : ∀ j ≤ N, v j ≤ v n) : n ≤ m := by
  rcases le_total n m with h|h
  · exact h
  · apply last n hn
    linarith [inc m n h hn,opt m hm]

theorem active_gate (price value a : ℝ) (ha : 0 ≤ a) (hb : a ≤ 1) :
    a*(value-price) ≤ max (value-price) 0 := by
  rcases le_total price value with h|h
  · exact le_trans (mul_le_of_le_one_left (sub_nonneg.mpr h) hb) (le_max_left _ _)
  · exact le_trans (mul_nonpos_of_nonneg_of_nonpos ha (sub_nonpos.mpr h)) (le_max_right _ _)

end
end ATG7A1
