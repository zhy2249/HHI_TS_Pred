module
public import TSPred.NonemptySupport
public import Init.Data.Nat.Sqrt.Lemmas

/-! Multiplicative minimax centre of the uncertain terminal odds multiplier
    [alpha/d,1]. In integer units the worst factor is max(t/alpha, d/t).
    Comparison clears the positive denominators; no approximate log or sqrt. -/
@[expose] public section
namespace TSPred.OddsCenter

def center (d alpha : Nat) :=
  let p := d*alpha
  let k := p.sqrt
  if p ≤ k*(k+1) then k else k+1

def noWorse (p c t : Nat) := max (c*c) p * t ≤ max (t*t) p * c

theorem minimax (d alpha t : Nat) : noWorse (d*alpha) (center d alpha) t := by
  let p := d*alpha
  let k := p.sqrt
  have klo : k*k ≤ p := Nat.sqrt_le _
  have khi : p < (k+1)*(k+1) := Nat.lt_succ_sqrt _
  change noWorse p (if p ≤ k*(k+1) then k else k+1) t
  by_cases left : t ≤ k
  · have below : t*t ≤ p := Nat.le_trans (Nat.mul_le_mul left left) klo
    by_cases choose : p ≤ k*(k+1)
    · simp [choose,noWorse,Nat.max_eq_right below,Nat.max_eq_right klo,Nat.mul_le_mul_left p left]
    · simp only [choose,↓reduceIte,noWorse,Nat.max_eq_right below,Nat.max_eq_left (Nat.le_of_lt khi)]
      have kt : (k+1)*t ≤ p := Nat.le_trans (Nat.mul_le_mul_left _ left) (by rw [Nat.mul_comm];omega)
      simpa only [Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm] using Nat.mul_le_mul_left (k+1) kt
  · have gt : k+1 ≤ t := by omega
    have above : p ≤ t*t := Nat.le_trans (Nat.le_of_lt khi) (Nat.mul_le_mul gt gt)
    by_cases choose : p ≤ k*(k+1)
    · simp only [choose,↓reduceIte,noWorse,Nat.max_eq_right klo,Nat.max_eq_left above]
      have kt := Nat.le_trans choose (Nat.mul_le_mul_left k gt)
      simpa only [Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm] using Nat.mul_le_mul_left t kt
    · simp only [choose,↓reduceIte,noWorse,Nat.max_eq_left (Nat.le_of_lt khi),Nat.max_eq_left above]
      simpa only [Nat.mul_assoc,Nat.mul_comm,Nat.mul_left_comm] using Nat.mul_le_mul_left (t*(k+1)) gt

/-- Both endpoints' terminal odds contain the same positive factor: native
    last-survival mass divided by its complement. It cancels from the ratio. -/
theorem common_odds_factor (p c t k : Nat) (pos : 0 < k) :
    k*(max (c*c) p*t) ≤ k*(max (t*t) p*c) ↔ noWorse p c t := by
  exact Nat.mul_le_mul_left_iff pos

end TSPred.OddsCenter
