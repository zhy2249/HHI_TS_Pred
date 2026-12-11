module
public import TSPred.AmplitudeCentroid
/-! R34. Predict the remaining error from the signed innovation between the
    actual before-DBF and final-clipped reconstructions. Normative scale is k/16. -/
@[expose] public section
namespace TSPred.InnovationGain
open TSPred.AmplitudeCentroid

def round16 (z : Int) := if z<0 then -((-z+8)/16) else (z+8)/16
def update (lo hi before final k : Int) := clamp lo hi (final+round16 (k*(final-before)))

theorem antisymmetric (z : Int) : round16 (-z) = -round16 z := by
  unfold round16
  split <;> split <;> omega

theorem precision (z : Int) : -8 ≤ 16*round16 z-z ∧ 16*round16 z-z ≤ 8 := by
  unfold round16
  split <;> omega

theorem full_step (x : Int) : round16 (16*x) = x := by unfold round16;split <;> omega

theorem neutral {lo hi x before : Int} (legal : lo≤x ∧ x≤hi) :
    update lo hi before x 0 = x := by unfold update round16 clamp;simp;omega

theorem quadratic (s t k : Rat) : t*(t*k*k-2*s*k)+s*s=(t*k-s)*(t*k-s) := by grind

/-- When count and signed error are known, a common integer displacement needs
    no approximation to price against the original samples. -/
theorem bucket (d : Int) (errors : List Int) :
    (errors.map (fun e => d*d-2*e*d)).sum = (errors.length:Int)*d*d-2*errors.sum*d := by
  induction errors with
  | nil => simp
  | cons e xs ih => simp only [List.map_cons,List.sum_cons,List.length_cons,Int.natCast_succ,ih];grind

def motion (t down up k : Int) := max (-down) (min up (round16 (k*t)))

theorem bounded_motion (t down up k : Int) (d : 0≤down) (u : 0≤up) :
    -down≤motion t down up k ∧ motion t down up k≤up := by unfold motion;omega

theorem exact_displacement (lo hi x before k : Int) (inside : lo≤x ∧ x≤hi) :
    update lo hi before x k-x = motion (x-before) (x-lo) (hi-x) k := by
  unfold update clamp motion
  omega

/-- A unit trust radius in the signed native innovation is enforced by the
    transmitted alphabet. This permits capping both histogram headrooms at |t|. -/
theorem radius (t k : Int) (legal : -16≤k ∧ k≤16) :
    -(t.natAbs : Int)≤round16 (k*t) ∧ round16 (k*t)≤(t.natAbs : Int) := by
  have eps:=precision (k*t)
  by_cases nonneg : 0≤t
  · have a := Int.mul_le_mul_of_nonneg_right legal.1 nonneg
    have b := Int.mul_le_mul_of_nonneg_right legal.2 nonneg
    omega
  · have a := Int.mul_le_mul_of_nonpos_right legal.1 (by omega : t≤0)
    have b := Int.mul_le_mul_of_nonpos_right legal.2 (by omega : t≤0)
    omega

theorem cap_rooms (t down up k : Int) (rooms : 0≤down ∧ 0≤up) (legal : -16≤k ∧ k≤16) :
    motion t down up k = motion t (min down t.natAbs) (min up t.natAbs) k := by
  have := radius t k legal
  unfold motion
  omega
end TSPred.InnovationGain
