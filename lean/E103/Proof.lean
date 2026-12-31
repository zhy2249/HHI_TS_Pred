import Std

namespace E103

-- For a deterministic interface, any faithful representation refines the quotient.
theorem refine {X Z A : Type} (observe : X → Z) (code : X → A) (decode : A → Z)
    (faithful : ∀ x, decode (code x) = observe x)
    (x y : X) (e : code x = code y) : observe x = observe y := by
  rw [← faithful x, ← faithful y, e]

-- Joint optimality of a prefix/suffix resource step given a feasible split.
theorem budgetStep (a b c d : Int) (p : a ≤ b) (q : c ≤ d) : a+c ≤ b+d := by omega

-- Positive denominator. Preserve floor-quotient comparisons without a divider.
theorem liftRatio (m n t : Nat) (hn : 0 < n) :
    m/n ≤ t ↔ m < (t+1)*n := by
  rw [← Nat.lt_succ_iff, Nat.div_lt_iff_lt_mul hn]

def H (x : Int) := max 0 (x-16)+max 0 (x-48)
def v (k : Int) := if k < 128 then 56*k else if k < 256 then 40*k+2048 else 16*k+8192
def c (k : Int) := if k < 128 then 21*k else if k < 256 then 3*k+2304 else 12*(512-k)

theorem coefficient (k : Int) (p : 1 ≤ k) (q : k ≤ 511) :
    v k ≤ 16384 ∧ 0 ≤ c k ∧ c k ≤ 3072 ∧ 14 ≤ v k - 2*c k := by
  unfold v c
  by_cases a : k < 128
  · simp only [ite_eq_left a]
    omega
  · by_cases b : k < 256
    · simp only [ite_eq_right a, ite_eq_left b]
      omega
    · simp only [ite_eq_right a, ite_eq_right b]
      omega

theorem continuity (d h : Int) :
    128*(56*d+21*h) = 7168*d+2688*h ∧
    7168*d+2688*h+128*(40*d+3*h) = 16384*d+256*(12*h-16*d) := by omega

theorem derivative (j k : Int) (hj : 14 ≤ j-2*k) (hk : 0 ≤ k) :
  14 ≤ j ∧ 14 ≤ j+k ∧ 14 ≤ j-k ∧ 14 ≤ j+2*k ∧ 14 ≤ j-2*k := by omega

theorem increment (x : Int) : 0 ≤ H (x+1) - H x ∧ H (x+1)-H x ≤ 2 := by
  unfold H
  omega

theorem horizontal (d x : Int) (ha : -96 ≤ d) (hb : d ≤ 96)
    (hx : x = d ∨ x = -d) (pos : 0 ≤ x) :
    1280 ≤ 8192+112*d+42*H x ∧
    1280 ≤ 8192+80*d+6*H x ∧
    1280 ≤ 8192+32*d-24*H x ∧
    1280 ≤ 8192-24*H x := by
  unfold H
  omega

theorem roundedOpposite (n : Int) :
    (n+4095)/8192+(-n+4096)/8192=0 := by omega

theorem clock (i j a : Nat) (hi : 192 ≤ i) (hj : j ≤ 32) (ha : a ≤ 190) :
    192+j=(192+j)%256 ∧ (i+j ≤ a ↔ (192+j)%256 ≤ a) := by
  have m : (192+j)%256 = 192+j := Nat.mod_eq_of_lt (by omega)
  omega

theorem publish (b s M : Int) (p : -M ≤ b ∧ b ≤ M) (q : -M ≤ 2*s ∧ 2*s ≤ M) :
    -M ≤ b+(2*s-b+128)/256 ∧ b+(2*s-b+128)/256 ≤ M := by omega

theorem alias305 (q : Nat) : (1+2*q+1)/2 = (1+2*q+0)/2+1 := by omega

-- A pair of price corrections cannot reverse a strict ordering unless its original gap is small.
theorem ordering (a b u v : Int) (ha : a < b) (hb : b + v ≤ a + u) :
    0 < b-a ∧ b-a ≤ u-v := by omega

end E103
