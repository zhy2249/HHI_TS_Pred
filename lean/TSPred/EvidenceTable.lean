module
public import TSPred.TemporalEvidence
@[expose] public section
namespace TSPred.EvidenceTable

abbrev W := 16777216

/-- The original Q24 rounding uses a grid in 1/128-bit steps. The last
    valid score rounds to index 3200, even below the saturating branch. -/
def index (d : Nat) := (d+128)/256

theorem index_bound {d : Nat} (h : d<25*32768) : index d ≤ 3200 := by
  unfold index
  omega

def denom (m : Nat → Nat) (i : Nat) := W + m (i%128) * 2^(i/128)
def entry (m : Nat → Nat) (i : Nat) :=
  (W*W+denom m i/2) / denom m i

def lookup (m : Nat → Nat) (d : Nat) := if d≥819200 then 0 else entry m (index d)

theorem exact_minority (m : Nat → Nat) (d : Nat) :
    lookup m d = TemporalEvidence.minority m d := by rfl

def weight (m : Nat → Nat) (s : Int) :=
  if s≥819200 then W else if s≤ -819200 then 0 else
    let t:=entry m (index s.natAbs)
    if s<0 then t else W-t

theorem exact_weight (m : Nat → Nat) (s : Int) :
    weight m s = TemporalEvidence.weight m s := by
  unfold TemporalEvidence.weight
  rw [← exact_minority]
  change weight m s = if s<0 then lookup m s.natAbs else W-lookup m s.natAbs
  unfold weight lookup
  by_cases lo : s ≤ -819200
  · simp [lo,show ¬s≥819200 by omega,show s<0 by omega,show s.natAbs≥819200 by omega]
  by_cases hi : s ≥ 819200
  · simp [hi,show ¬s<0 by omega,show s.natAbs≥819200 by omega]
  simp [lo,hi,show ¬s.natAbs≥819200 by omega]

theorem widths (m : Nat → Nat) (i : Nat) (hi : i≤3200)
    (hm : ∀ k<128, m k < 33554432) :
    W ≤ denom m i ∧ denom m i < 2^51 ∧ W*W+denom m i/2 < 2^52 := by
  have p : 2^(i/128) ≤ 33554432 :=
    Nat.pow_le_pow_right (by decide : 0<2) (by omega : i/128 ≤ 25)
  have q:=hm (i%128) (by omega)
  have t:=Nat.mul_le_mul (Nat.le_of_lt q) p
  unfold denom W
  omega

def full (a b w : Nat) := ((W-w)*(64*a+32)+w*(64*b+32)+W/2)/W/64
def blend (a b w : Nat) := ((W-w)*a+w*b+W/2+W/128)/W

/-- Pulling 64 out of the numerator preserves the half-unit of
    midpoint rounding and the separate half-unit of Q24 mixing. -/
theorem factor (a b w : Nat) (small : w≤W) :
    full a b w = blend a b w := by
  have eq : (W-w)*(64*a+32)+w*(64*b+32)+W/2 =
      64*((W-w)*a+w*b+W/2+W/128) := by
    have e : W-w+w=W := Nat.sub_add_cancel small
    rw [Nat.mul_add (W-w),Nat.mul_add w]
    have a₁ : (W-w)*(64*a) = 64*((W-w)*a) := by ac_rfl
    have b₁ : w*(64*b) = 64*(w*b) := by ac_rfl
    rw [a₁,b₁]
    unfold W at *
    omega
  unfold full blend
  rw [eq,Nat.div_div_eq_div_mul]
  unfold W at *
  omega

theorem numerator (a b w : Nat) (ha : a≤511) (hb : b≤511) (small : w≤W) :
    (W-w)*a+w*b+W/2+W/128 < 2^33 ∧ blend a b w ≤ 511 := by
  have p := Nat.mul_le_mul_left (W-w) ha
  have q := Nat.mul_le_mul_left w hb
  unfold blend
  unfold W at *
  omega

end TSPred.EvidenceTable
