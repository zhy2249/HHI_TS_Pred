module

public import ATG5.Arithmetic
/-! The order part of E4 and the analytic core of F2. The domain need not
be a simplex: points carry their tail weights as a map z. -/
public section
namespace ATG5
noncomputable section
open Finset

section Order
variable {P I : Type*} [Fintype I]
def bill (z : P → I → ℝ) (s : ℝ) (x w : P) : ℝ :=
  s * ∑ i, max (z x i - z w i) 0

def probe (z : P → I → ℝ) (s : ℝ) (w x : P) : ℝ :=
  s * ∑ i, min 1 (1-z w i+z x i)

def region (z : P → I → ℝ) (f : P → ℝ) (a : ℝ) (v : I → ℝ) : Prop :=
  ∀ x, f x ≤ a + ∑ i, v i * z x i

theorem probe_diff (z : P → I → ℝ) (s : ℝ) (x w : P) :
    probe z s w x + bill z s x w =
    probe z s w w + (∑ i, s * z x i) - (∑ i, s * z w i) := by
  unfold probe bill
  simp only [mul_sum, ← sum_add_distrib, ← sum_sub_distrib]
  apply sum_congr rfl
  intro i _
  rw [show 1 - z w i + z w i = 1 by ring, min_self]
  rcases le_total (z x i) (z w i) with h|h
  · rw [min_eq_right (by linarith), max_eq_right (by linarith)]
    ring
  · rw [min_eq_left (by linarith), max_eq_left (by linarith)]
    ring

theorem exposes (z : P → I → ℝ) (s : ℝ) (f : P → ℝ) (w : P)
    (hf : ∀ x, f x - f w ≤ bill z s x w) :
    region z (fun x => f x + probe z s w x)
      (f w + probe z s w w - ∑ i, s*z w i) (fun _ => s) := by
  intro x
  dsimp
  linarith [probe_diff z s x w, hf x]

/-- No convexity or concavity assumption on the spectra. It even suffices
to check just the explicit translated grid functions. -/
theorem complete_order (z : P → I → ℝ) (s : ℝ) (f g : P → ℝ)
    (hg : ∀ x w, g x - g w ≤ bill z s x w) :
    (∀ x, f x ≤ g x) ↔
    ∀ w a v, region z (fun x => g x + probe z s w x) a v →
             region z (fun x => f x + probe z s w x) a v := by
  constructor
  · intro h w a v hr x
    exact (add_le_add_left (h x) _).trans (hr x)
  · intro h w
    have t := h w _ _ (exposes z s g w (fun x => hg x w)) w
    dsimp at t
    linarith

end Order

def line (c f t : ℝ) := (1-t)*c+t*f
def high (c f t : ℝ) := min f (c+t*f)
def low (c f t : ℝ) := max c (t*f)

theorem partner_slack (u v t : ℝ) :
    line u v t - low u v t = min ((1-t)*u) (t*(v-u)) := by
  unfold line low
  rcases le_total u (t*v) with h|h
  · rw [max_eq_right h, min_eq_left (by linarith)]
    ring
  · rw [max_eq_left h, min_eq_right (by linarith)]
    ring

theorem obstruction (c f t : ℝ) :
    high c f t - line c f t = min ((1-t)*(f-c)) (t*c) := by
  unfold high line
  rcases le_total f (c+t*f) with h|h
  · rw [min_eq_left h, min_eq_left (by linarith)]
    ring
  · rw [min_eq_right h, min_eq_right (by linarith)]
    ring

theorem exact_cancellation (c f t : ℝ) :
    high c f t + low (f-c) f t = (1+t)*f := by
  have h := partner_slack (f-c) f t
  rw [show f-(f-c) = c by ring] at h
  have g := obstruction c f t
  unfold line at *
  linarith

/-- For arbitrary spectra, not only the extreme grid. -/
theorem partner_iff (A : ℝ → ℝ) (c f u v : ℝ) :
    (∀ t, 0 < t → t < 1 → A t + low u v t ≤ line c f t + line u v t) ↔
    (∀ t, 0 < t → t < 1 →
      (A t - line c f t)/(1-t) ≤ u ∧ (A t - line c f t)/t ≤ v-u) := by
  have e (t : ℝ) (ht : 0 < t) (he : t < 1) :
      A t + low u v t ≤ line c f t + line u v t ↔
      (A t - line c f t)/(1-t) ≤ u ∧ (A t - line c f t)/t ≤ v-u := by
    rw [div_le_iff₀ (by linarith : 0 < 1-t), div_le_iff₀ ht, mul_comm u, mul_comm (v-u),
      ← le_min_iff, ← partner_slack]
    constructor <;> intro h <;> linarith
  exact ⟨fun h t a b => (e t a b).mp (h t a b), fun h t a b => (e t a b).mpr (h t a b)⟩

theorem least_universal_partner (c f u v : ℝ) (hc : 0 < c) (hf : c < f) :
    (∀ t, 0 ≤ t → t ≤ 1 → high c f t + low u v t ≤ line c f t + line u v t)
    ↔ f-c ≤ u ∧ c ≤ v-u := by
  constructor
  · intro h
    have hp : 0 < f := by linarith
    let t := (f-c)/f
    have ht : 0 < t := div_pos (by linarith) hp
    have he : t < 1 := (div_lt_one hp).mpr (by linarith)
    have heq : t*f = f-c := div_mul_cancel₀ _ hp.ne'
    have hm := h t ht.le he.le
    have hmin : min ((1-t)*(f-c)) (t*c) ≤ min ((1-t)*u) (t*(v-u)) := by
      rw [← partner_slack, ← obstruction]
      linarith
    have bal : (1-t)*(f-c) = t*c := by linarith
    rw [bal, min_self, le_min_iff] at hmin
    have hleft : (1-t)*(f-c) ≤ (1-t)*u := by rw [bal]; exact hmin.1
    exact ⟨le_of_mul_le_mul_left hleft (by linarith), le_of_mul_le_mul_left hmin.2 ht⟩
  · rintro ⟨h₁,h₂⟩ t ht he
    have hm := min_le_min (mul_le_mul_of_nonneg_left h₁ (sub_nonneg.mpr he))
      (mul_le_mul_of_nonneg_left h₂ ht)
    rw [← partner_slack, ← obstruction] at hm
    linarith

end
end ATG5
