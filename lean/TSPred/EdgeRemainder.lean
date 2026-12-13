module
public import TSPred.EdgeEvidence
public import TSPred.PrefixInnovation
@[expose] public section
namespace TSPred.EdgeRemainder
open EdgeEvidence

/-- S is the sum of the known zero indicators on one boundary,
    h the number of sites, and E the two endpoints summed. -/
def numerator (h s e : Int) := 2*s-h*e
def signal (h s e : Int) := if h≤0 then 0 else (256*numerator h s e+h/2)/h

theorem affine (a b : Int) (n : Nat) :
    numerator ((n:Int)+1) (((List.range (n+1)).map (slope a b n)).sum)
      (slope a b n 0+slope a b n n)=0 := by
  unfold numerator
  rw [affine_sum];omega

theorem mirror (h s x y : Int) : signal h s (x+y)=signal h s (y+x) := by
  rw [Int.add_comm x y]

theorem neutral (h s e : Int) (h0 : numerator h s e=0) : signal h s e=0 := by
  unfold signal
  split
  · rfl
  · rw [h0]
    apply Int.ediv_eq_zero_of_lt <;> omega

theorem small (a b : Int) :
    signal 1 a (a+a)=0 ∧ signal 2 (a+b) (a+b)=0 := by
  constructor <;> apply neutral <;> unfold numerator <;> omega

theorem bounds (h s e : Int) (len : 0≤h) (sites : 0≤s ∧ s≤h) (ends : 0≤e ∧ e≤2) :
    -512≤signal h s e ∧ signal h s e≤512 := by
  have x:=Int.mul_le_mul_of_nonneg_left ends.1 len
  have y:=Int.mul_le_mul_of_nonneg_left ends.2 len
  have p : -2*h≤numerator h s e ∧ numerator h s e≤2*h := by unfold numerator;grind
  unfold signal
  split
  · omega
  · constructor
    · apply (Int.le_ediv_iff_mul_le (by omega : 0<h)).mpr
      omega
    · apply Int.le_of_lt_add_one
      apply (Int.ediv_lt_iff_lt_mul (by omega : 0<h)).mpr
      omega

/-- Separation from the prior edge predictor. R86 uses the far end
    relative to a native skip count; this signal measures the part
    that cannot be obtained by linear endpoint interpolation. -/
theorem identity (h s near far : Int) :
    2*s = h*(near+far)+numerator h s (near+far) := by unfold numerator;omega

theorem combined (a b : Int) (ha : -512≤a ∧ a≤512) (hb : -512≤b ∧ b≤512) :
    (a+b).natAbs≤1024 := by omega

end TSPred.EdgeRemainder
