import Std

/- E10.2. Independent integer lemmas. No floating-point or source assumptions. -/
namespace E102
def V (k : Int) := 7*k - 2*(max 0 (k-128)+max 0 (k-256)+max 0 (k-384))
def T (k : Int) := 21*k - 18*max 0 (k-128) - 12*max 0 (k-256) - 6*max 0 (k-384)
def H (d : Int) := max 0 (d-16) + max 0 (d-48)
def rp (b : Int) := (b+4095)/8192
def rm (b : Int) := (b+4096)/8192

theorem mirror (a : Int) : rp a + rm (-a) = 0 := by
  unfold rp rm
  omega

theorem slopes (k : Int) (h : 1 ≤ k) (e : k ≤ 511) :
    7 ≤ V k ∧ V k ≤ 2047 ∧ 0 ≤ T k ∧ T k ≤ 3072 ∧ T k ≤ 3*V k := by
  unfold V T
  omega

theorem ramp (d : Int) : 0 ≤ H (d+1) - H d ∧ H (d+1)-H d ≤ 2 := by
  unfold H
  omega

-- Bound the effective signed numerator step in each open piece and at a knot.
theorem direction (v t : Int) (a : 7 ≤ v) (b : -3*v ≤ t) (c : t ≤ 3*v) :
    14 ≤ 8*v ∧ 14 ≤ 8*v+t ∧ 14 ≤ 8*v+2*t ∧
    14 ≤ 8*v-t ∧ 14 ≤ 8*v-2*t := by omega

theorem row (d x : Int) (a : -96 ≤ d) (b : d ≤ 96)
    (h : x = d ∨ x = -d) (u : 0 ≤ x) :
    1280 ≤ 8192 + 112*d + 42*H x ∧
    1280 ≤ 8192 + 80*d + 6*H x ∧
    1280 ≤ 8192 + 48*d - 18*H x ∧
    1280 ≤ 8192 + 16*d - 30*H x ∧
    1280 ≤ 8192 - 30*H x := by
  unfold H
  omega

theorem publish (b s M : Int) (hb : -M ≤ b ∧ b ≤ M) (hs : -M ≤ s ∧ s ≤ M) :
    -M ≤ b + (s-b+128)/256 ∧ b+(s-b+128)/256 ≤ M := by omega

theorem ageRepair (j c : Nat) (hj : 192 ≤ j) (hc : c ≤ 32) :
    (192+c)%256 = 192+c ∧ (∀ v : Nat, v ≤ 190 → (j+c ≤ v ↔ 192+c ≤ v)) := by
  constructor
  · apply Nat.mod_eq_of_lt
    omega
  · intro v hv
    omega

-- A projection of z = q*m+r, m = B-1. The clipped high-remainder flag is necessary.
theorem recover (m q r : Nat) (hm : 0 < m) (hr : r ≤ m) :
    (q*m + r - (if r = m then 1 else 0)) / m = q := by
  have e : r - (if r = m then 1 else 0) < m := by split <;> omega
  have f : q*m + r - (if r = m then 1 else 0) =
        (r - (if r = m then 1 else 0)) + m*q := by
    rw [Nat.mul_comm q m]
    split <;> omega
  rw [f,Nat.add_mul_div_left _ _ hm,Nat.div_eq_of_lt e,Nat.zero_add]

theorem packet {n : Nat} (f g : Nat → Int)
    (h : ∀ i, i < n → f i ≤ g i) :
    (List.range n |>.map f).sum ≤ (List.range n |>.map g).sum := by
  induction n with
  | zero => simp
  | succ n ih =>
    have hp := ih (fun i hi => h i (by omega))
    have hl := h n (by omega)
    simp only [List.range_succ, List.map_append, List.sum_append,
               List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Int.add_zero]
    omega
end E102
