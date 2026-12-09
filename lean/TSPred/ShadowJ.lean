module
public import TSPred.InterOwner
public import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith

@[expose] public section
namespace TSPred.R17.ShadowJ
open R16.InterOwner

/-- Scope: scores from one native transform comparison with the same prior
    alternatives, reconstruction path, scale selection and CABAC entrance. -/
def incremental (prior anchor test : ℝ) := min prior test - min prior anchor

theorem improves (p a b : ℝ) : incremental p a b < 0 ↔ b < a ∧ b < p := by
  unfold incremental
  rw [sub_neg]
  simp only [lt_min_iff,min_lt_iff]
  constructor
  · intro h
    constructor <;> rcases h with ⟨h₁,h₂⟩ <;> rcases h₁ with h₁|h₁ <;>
      rcases h₂ with h₂|h₂ <;> linarith
  · exact fun h => ⟨Or.inr h.2,Or.inr h.1⟩

theorem worsens (p a b : ℝ) : 0 < incremental p a b ↔ a < b ∧ a < p := by
  rw [← improves]
  unfold incremental
  rw [sub_pos,sub_neg]

theorem rejected_pair (p a b : ℝ) (ha : p ≤ a) (hb : p ≤ b) :
    incremental p a b = 0 := by simp [incremental,min_eq_left ha,min_eq_left hb]

/-- A candidate cannot produce a larger change in the current best cost
    than its raw change in cost. Other decisions can still override this one. -/
theorem change_bound (p a b : ℝ) : |incremental p a b| ≤ |b-a| := by
  unfold incremental
  rw [abs_le]
  have s := le_abs_self (b-a)
  have t := neg_le_abs (b-a)
  rcases le_total p a with hp | hp <;> rcases le_total p b with hq | hq
  · rw [min_eq_left hp,min_eq_left hq]; constructor <;> linarith
  · rw [min_eq_left hp,min_eq_right hq]; constructor <;> linarith
  · rw [min_eq_right hp,min_eq_left hq]; constructor <;> linarith
  · rw [min_eq_right hp,min_eq_right hq]; constructor <;> linarith

/-- Native witness buckets. Invalid TS results are tracked separately from
    finite raw differences. The sentinel is still legal in a min operation. -/
def bucket (p : UInt64) (a b : Point) : Nat :=
  if a.invalid || b.invalid then
    if a.invalid && b.invalid then 0 else if a.invalid then 1 else 2
  else if beatsBoth a b p then 3
  else if beatsBoth b a p then 4
  else if (score b).toNat < (score a).toNat then 5
  else if (score a).toNat < (score b).toNat then 6
  else 7

end TSPred.R17.ShadowJ
