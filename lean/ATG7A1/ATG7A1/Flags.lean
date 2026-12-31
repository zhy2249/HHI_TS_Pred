module
public import Mathlib.Analysis.SpecialFunctions.Log.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Positivity
public import Mathlib.Tactic.FieldSimp
/-! Finite lattice parts of E7-A1 D2–D4. -/
@[expose] public section
namespace ATG7A1
open Finset
noncomputable section

section Lattice
variable {L : Type*} [Lattice L]

def Super (f : L → ℝ) : Prop :=
  ∀ p q, f p + f q ≤ f (p ⊔ q) + f (p ⊓ q)
def Opt (f : L → ℝ) (p : L) : Prop := ∀ z, f z ≤ f p
def GreatestOpt (f : L → ℝ) (p : L) : Prop :=
  Opt f p ∧ ∀ z, Opt f z → z ≤ p
def Increments (f g : L → ℝ) : Prop :=
  ∀ p q, p ≤ q → g q - g p ≤ f q - f p
def tilt (f r : L → ℝ) (x : ℝ) (p : L) : ℝ := f p - x*r p

theorem join_opt {f : L → ℝ} (hf : Super f) {x y : L} (hx : Opt f x) (hy : Opt f y) :
    Opt f (x ⊔ y) := by
  intro z
  linarith [hx z,hy (x ⊓ y),hf x y]

theorem greatest_exists [Fintype L] [Nonempty L] {f r : L → ℝ} (hf : Super f)
    (hr : StrictMono r) : ∃ x, GreatestOpt f x := by
  classical
  obtain ⟨t,_,ht⟩ := exists_max_image univ f univ_nonempty
  let S := univ.filter (Opt f)
  have h : t ∈ S := mem_filter.mpr ⟨mem_univ _,fun z => ht z (mem_univ _)⟩
  obtain ⟨x,hx,hmax⟩ := exists_max_image S r ⟨t,h⟩
  have ox := (mem_filter.mp hx).2
  refine ⟨x,ox,?_⟩
  intro y hy
  have e := hmax (x ⊔ y) (mem_filter.mpr ⟨mem_univ _, join_opt hf ox hy⟩)
  by_contra he
  have lt : x < x ⊔ y := lt_of_le_not_ge le_sup_left (fun hle => he (le_sup_right.trans hle))
  exact (not_lt_of_ge e) (hr lt)

/-- The same statement also covers optima on the lower interval [0,W]. -/
theorem flag_comparison {f g : L → ℝ} (hf : Super f) (h : Increments f g)
    {p q : L} (hp : GreatestOpt f p) (hq : ∀ z, z ≤ q → g z ≤ g q) :
    q ≤ p := by
  have e : Opt f (p ⊔ q) := by
    intro z
    linarith [hf p q,h _ _ (inf_le_right : p ⊓ q ≤ q),hq (p ⊓ q) inf_le_right,hp.1 z]
  exact le_sup_right.trans (hp.2 _ e)

theorem super_tilt {f r : L → ℝ} (h : Super f)
    (hmod : ∀ p q, r p + r q = r (p ⊔ q) + r (p ⊓ q)) (a : ℝ) :
    Super (tilt f r a) := by
  intro p q
  unfold tilt
  linarith [h p q,congrArg (fun x => a*x) (hmod p q)]

theorem causal_tilt {f g r : L → ℝ} (hf : Super f) (h : Increments f g)
    (hmod : ∀ p q, r p + r q = r (p ⊔ q) + r (p ⊓ q)) (a : ℝ)
    {p q : L} (hp : GreatestOpt (tilt f r a) p) (hq : Opt (tilt g r a) q) : q ≤ p := by
  refine flag_comparison (super_tilt hf hmod a) ?_ hp (g := tilt g r a) (fun z _ => hq z)
  intro x y hxy
  unfold tilt
  linarith [h x y hxy]

theorem threshold_nested {f r : L → ℝ} (hf : Super f) (hr : Monotone r)
    (hmod : ∀ p q, r p + r q = r (p ⊔ q) + r (p ⊓ q))
    {a b : ℝ} (hab : a ≤ b) {p q : L}
    (hp : GreatestOpt (tilt f r a) p) (hq : Opt (tilt f r b) q) : q ≤ p := by
  refine flag_comparison (super_tilt hf hmod a) ?_ hp (g := tilt f r b) (fun z _ => hq z)
  intro x y hxy
  unfold tilt
  nlinarith [mul_nonneg (sub_nonneg.mpr hab) (sub_nonneg.mpr (hr hxy))]

theorem restricted_bound {f r : L → ℝ} (hf : Super f) (hr : Monotone r)
    {p q w : L} (hp : GreatestOpt f p) (hqw : q ≤ w)
    (hq : ∀ z, z ≤ w → f z ≤ f q) :
    r q ≤ r (p ⊓ w) := by
  apply hr
  refine le_inf ?_ hqw
  exact flag_comparison hf (g := f) (fun _ _ _ => le_rfl) hp
    (fun z hz => hq z (hz.trans hqw))
end Lattice

/-- Discrete integration of the upper envelope. The active line on a
piece has the same intercept and slope at both endpoints. -/
theorem envelope (F price intercept slope : ℕ → ℝ) (n : ℕ)
    (l : ∀ i < n, F i = intercept i - price i*slope i)
    (u : ∀ i < n, F (i+1) = intercept i - price (i+1)*slope i) :
    ∑ i ∈ range n, (price (i+1)-price i)*slope i = F 0-F n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [sum_range_succ,ih (fun i hi => l i (by omega)) (fun i hi => u i (by omega))]
    linarith [l n (by omega),u n (by omega)]

/-- Common thresholds control all resource inequalities with one choice. -/
theorem resources (old total oldPart newPart oldMI newMI : ℝ)
    (h : oldMI ≤ oldPart) (g : newMI ≤ newPart) :
    total-oldPart ≤ total-oldMI ∧ total-newPart ≤ total-newMI ∧
    old-oldPart ≤ old-oldMI ∧ total-oldPart-newPart ≤ total-oldMI-newMI := by
  constructor
  · linarith
  constructor
  · linarith
  exact ⟨by linarith,by linarith⟩
end
end ATG7A1
