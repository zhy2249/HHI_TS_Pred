module
public import TSPred.BracketOdds
@[expose] public section
namespace TSPred.SuffixPool

/-- A nonempty group has not yet signalled a hit. At the current
    position only a zero must be followed by a nonempty suffix. For
    tail zero mass s/d the extra odds factor is d/(d-s). -/
theorem conditional_odds (p z d s : Nat) :
    (p*d)*z*(d-s) = (z*(d-s))*p*d := by ac_rfl

/-- Appending one additional opportunity with hit mass h/d cannot
    increase this factor. The original survival mass is s/t. -/
theorem longer (s t h d : Nat) (hs : s<t) (hh : h≤d) (_hd : 0<d) :
    (t*d)*(t-s) ≤ t*(t*d-s*(d-h)) := by
  have h1 := Nat.mul_le_mul_left s (show d-h≤d by omega)
  have h2 := Nat.mul_le_mul_right d (show s≤t by omega)
  rw [Nat.mul_assoc,Nat.mul_sub_left_distrib]
  apply Nat.mul_le_mul_left
  rw [Nat.mul_comm d t,Nat.mul_comm d s]
  omega

/-- The common rule receives the two actual scan indices, the number of
    prior nonzeros in this CG and the remaining regular budget before the
    significance decision. The caller never visits an inferred bin. -/
def remaining (ts marked : Bool) (pos last seen budget threshold : Nat) :=
  let k := if ts then last-pos else pos-last
  if marked && seen==0 && k>0 && k<16 && threshold+k≤budget then k else 0

theorem can_reach (ts marked : Bool) (pos last seen budget threshold : Nat)
    (h : remaining ts marked pos last seen budget threshold ≠ 0) :
    let k := remaining ts marked pos last seen budget threshold
    k<16 ∧ seen=0 ∧ threshold ≤ budget-k := by
  unfold remaining at *
  simp only [Bool.and_eq_true,beq_iff_eq,decide_eq_true_eq] at *
  split at h <;> simp_all <;> omega

/-- Integer coordinates for the discordant squared score. The denominator
    is arbitrary; the fitter uses a common multiple of all pooled weights. -/
structure Cell where
  a : Int
  b : Int
  x : Int
  deriving Inhabited

def gradient (c : Cell) (d : Int) := (c.a+c.b)*c.x-d*c.a

def certificate (d : Int) : Int → Int → List Cell → Bool
  | carry, _, [] => carry == 0
  | carry, prev, c::cs =>
    decide (0≤carry ∧ carry*(prev-c.x)=0 ∧ 0≤c.a ∧ 0≤c.b ∧ 0≤c.x ∧ c.x≤prev) &&
      certificate d (carry+gradient c d) c.x cs

def ordered : Int → List Int → Bool
  | _, [] => true
  | last, y::ys => decide (0≤y ∧ y≤last) && ordered y ys

def loss (d : Int) : List Cell → List Int → Int
  | c::cs, y::ys => BracketOdds.score c.a c.b y d + loss d cs ys
  | _,_ => 0

theorem square (t : Int) : 0≤t^2 := by
  rw [show t^2=t*t by grind]
  by_cases h : 0≤t
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)

theorem certificate_bound (d : Int) (cs : List Cell) (ys : List Int) (carry prev upper : Int)
    (valid : certificate d carry prev cs = true)
    (other : ordered upper ys = true) (len : cs.length=ys.length) :
    loss d cs (cs.map Cell.x) ≤ loss d cs ys + 2*carry*(upper-prev) := by
  induction cs generalizing carry prev upper ys with
  | nil =>
    simp [certificate] at valid
    simp [loss,valid]
  | cons c cs ih =>
    cases ys with
    | nil => simp at len
    | cons y ys =>
      simp only [certificate, Bool.and_eq_true, decide_eq_true_eq] at valid
      simp only [ordered, Bool.and_eq_true, decide_eq_true_eq] at other
      simp only [List.length_cons, Nat.succ.injEq] at len
      have tail := ih ys (carry+gradient c d) c.x y valid.2 other.2 len
      have nn := Int.mul_nonneg (show 0≤c.a+c.b by omega) (square (y-c.x))
      have back := Int.mul_nonneg valid.1.1 (show 0≤upper-y by omega)
      have slack := valid.1.2.1
      simp only [List.map_cons,loss]
      have step :
          BracketOdds.score c.a c.b y d - BracketOdds.score c.a c.b c.x d +
          2*carry*(upper-prev) - 2*(carry+gradient c d)*(y-c.x) =
          (c.a+c.b)*(y-c.x)^2+2*(carry*(upper-y))-2*(carry*(prev-c.x)) := by
        unfold BracketOdds.score gradient
        grind
      omega

/-- Global optimality only over the specified ordered integer grid, for
    the stated proxy loss. The certificate also checks monotone feasibility. -/
theorem pool_optimal (d : Int) (cs : List Cell) (ys : List Int)
    (valid : certificate d 0 d cs = true)
    (other : ordered d ys = true) (len : cs.length=ys.length) :
    loss d cs (cs.map Cell.x) ≤ loss d cs ys := by
  simpa using certificate_bound d cs ys 0 d d valid other len

end TSPred.SuffixPool
