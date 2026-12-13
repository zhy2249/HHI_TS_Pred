module
public import TSPred.ChromaExposure
@[expose] public section
namespace TSPred.MatchedArea

/-- For each event the nominal success and failure weights are p,z.
    The true odds tilt is u*a or u*b, with unknown common multiplier u.
    Integrating out virtual nominal draws gives the discordant masses below.
    The normalizers are identical for both pair directions. -/
theorem cancels (p z r w a b u : Nat) :
    (u*a*p*z)*(r*w)*b = (p*z)*(u*b*r*w)*a := by ac_rfl

structure Event where
  area : Nat
  row : Nat
  bit : Bool
  deriving Inhabited, Repr

def up (e : Event) := if e.bit then 1023-2*e.row else 0
def down (e : Event) := if e.bit then 0 else 2*e.row+1

/-- Current and previous chroma observations in one actual native family
    and one picture contribute only when the areas differ. -/
def pair (a b : Event) : Nat × Nat :=
  if a.area=b.area then (0,0)
  else if a.area>b.area then (up a*down b, down a*up b)
  else (up b*down a, down b*up a)

theorem symmetric (a b : Event) : pair a b = pair b a := by unfold pair; grind

theorem unit_bound (a : Event) (h : a.row<512) :
    up a ≤ 1023 ∧ down a ≤ 1023 := by unfold up down; grind

theorem pair_bound (a b : Event) (ha : a.row<512) (hb : b.row<512) :
    (pair a b).1 ≤ 1023*1023 ∧ (pair a b).2 ≤ 1023*1023 := by
  have a1:=unit_bound a ha
  have b1:=unit_bound b hb
  unfold pair
  split
  · decide
  · split
    · exact ⟨Nat.mul_le_mul a1.1 b1.2,Nat.mul_le_mul a1.2 b1.1⟩
    · exact ⟨Nat.mul_le_mul b1.1 a1.2,Nat.mul_le_mul b1.2 a1.1⟩

/-- Symmetric log-odds corrections have reciprocal multipliers.
    The squared ratio, never a floating-point square root, drives Q10 rounding.
    For success:failure weights sqrt(A)*p : sqrt(B)*z, the condition for
    selecting a row at least k is exactly the comparison below. -/
abbrev passes (a b p z k : Nat) := b*(z*k)^2 ≤ a*(p*(512-k))^2

def project (a b j : Nat) : Nat :=
  (List.range 512).foldl (fun v k =>
    if passes a b (2*j+1) (1023-2*j) k then k else v) 0
    -- The scan tests thresholds from left to right.

theorem nested (a b p z lo hi : Nat) (h : lo≤hi)
    (step : passes a b p z hi) : passes a b p z lo := by
  have left := Nat.mul_le_mul_left b (Nat.pow_le_pow_left (Nat.mul_le_mul_left z h) 2)
  have right := Nat.mul_le_mul_left a (Nat.pow_le_pow_left
    (Nat.mul_le_mul_left p (show 512-hi ≤ 512-lo by omega)) 2)
  exact Nat.le_trans left (Nat.le_trans step right)

theorem origin (a b p z : Nat) : passes a b p z 0 := by simp [passes]

theorem grid_end (a b p z : Nat) (hb : b>0) (hz : z>0) :
    ¬ passes a b p z 512 := by
  have pos:=Nat.mul_pos hb (Nat.pow_pos (Nat.mul_pos hz (by decide : 0<512)) (n:=2))
  simp [passes] at *
  omega

/-- The code row lies between consecutive rational thresholds. This
    certificate directly checks the generated table without asserting
    optimality of either the assumed tilt model or of the whole codec. -/
def certified (a b j q : Nat) : Bool :=
  decide (q<512 ∧ passes a b (2*j+1) (1023-2*j) q ∧ ¬ passes a b (2*j+1) (1023-2*j) (q+1))

theorem unique (a b j q r : Nat) (x : certified a b j q) (y : certified a b j r) : q=r := by
  simp only [certified,decide_eq_true_eq] at x y
  by_cases h : q<r
  · exact False.elim (x.2.2 (nested _ _ _ _ (q+1) r (by omega) y.2.1))
  by_cases h' : r<q
  · exact False.elim (y.2.2 (nested _ _ _ _ (r+1) q (by omega) x.2.1))
  omega

end TSPred.MatchedArea
