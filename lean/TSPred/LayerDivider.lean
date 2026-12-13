module
public import TSPred.LayerSlope
@[expose] public section
namespace TSPred.LayerDivider
open TSPred.PrefixInnovation

/-- Long division for the once-per-picture slope. No product U*2^32
    is materialized in the C++ diagnostic. -/
def tick (d : Nat) (x : Nat × Nat) :=
  if 2*x.2<d then (2*x.1,2*x.2) else (2*x.1+1,2*x.2-d)

def run (d a : Nat) : Nat → Nat × Nat
  | 0 => (0,a)
  | n+1 => tick d (run d a n)

theorem tickLaw (d q r : Nat) (hr : r<d) :
    let t:=tick d (q,r)
    t.1*d+t.2=2*(q*d+r) ∧ t.2<d := by
  have e : (2*q+1)*d=2*(q*d)+d := by grind
  have m : (2*q)*d=2*(q*d) := by grind
  simp only [tick]
  split <;> simp only <;> omega

theorem correct (d a n : Nat) (h : a<d) :
    (run d a n).1*d+(run d a n).2 = a*2^n ∧
    (run d a n).2<d ∧ (run d a n).1<2^n := by
  induction n with
  | zero => simp [run,h]
  | succ n ih =>
    have step:=tickLaw d (run d a n).1 (run d a n).2 ih.2.1
    rw [run,Nat.pow_succ,Nat.mul_comm (2^n) 2,Nat.mul_left_comm a 2]
    simp only [ih.1] at step
    refine ⟨step.1,step.2,?_⟩
    unfold tick
    split <;> simp only <;> omega

def magnitude (negative : Bool) (d a : Nat) :=
  let (q,r):=run d a 32
  q + if (if negative then d<2*r else d≤2*r) then 1 else 0

theorem nearest (negative : Bool) (d a : Nat) (h : a<d) :
    let m:=magnitude negative d a
    2*m*d≤2*a*4294967296+d ∧ 2*a*4294967296≤2*m*d+d := by
  have id:=correct d a 32 h
  let q:=(run d a 32).1
  have e : 2*(q+1)*d=2*(q*d)+2*d := by grind
  have f : 2*q*d=2*(q*d) := by grind
  have g : 2*a*4294967296=2*(a*2^32) := by grind
  unfold q at e f
  simp only [magnitude]
  cases negative <;> simp only [Bool.false_eq_true,↓reduceIte] <;> split <;>
    first | omega | simp only [Nat.add_zero]; omega

/-- At most 2^22 measured events in a diagnostic cohort. Each contributes
    at most 2^20 in the score numerator, 2^38 in the curvature. -/
theorem limits (n u v r : Nat) (count : n≤2^22) (hu : u≤n*1048576)
    (hv : v≤n*274877906944) (hr : r<20099659687796+v) :
    u<20099659687796+v ∧ 20099659687796+v<2^63 ∧ 2*r<2^64 := by omega

end TSPred.LayerDivider
