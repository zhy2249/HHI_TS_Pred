module
public import TSPred.TemporalRank
@[expose] public section
namespace TSPred.SupportTransition

/-- Occupancy of the older and then the more recent complete quantized reference
    at each 4×4 site. Grid points in the same TU need not be independent. -/
structure Counts where
  zz : Nat
  zo : Nat
  oz : Nat
  oo : Nat
  deriving Repr, DecidableEq

def past0 (c : Counts) : Int := c.zz+c.zo
def past1 (c : Counts) : Int := c.oz+c.oo
def now0 (c : Counts) : Int := c.zz+c.oz
def now1 (c : Counts) : Int := c.zo+c.oo

/-- Products of the two posterior-mean numerators with the opposite row
    denominator, for beta(1/2,1/2) within each origin row. -/
def fromZero (c : Counts) : Int := (2*(c.zo:Int)+1)*(past1 c+1)
def fromOne (c : Counts) : Int := (2*(c.oo:Int)+1)*(past0 c+1)

def predicted (c : Counts) := (now0 c+1)*fromZero c + (now1 c+1)*fromOne c
def pooled (c : Counts) := 2*(now1 c+1)*(past0 c+1)*(past1 c+1)
def denominator (c : Counts) := 2*(past0 c+past1 c+2)*(past0 c+1)*(past1 c+1)

theorem positive_denominator (c : Counts) : 0 < denominator c := by
  unfold denominator past0 past1
  exact Int.mul_pos (Int.mul_pos (Int.mul_pos (by decide) (by omega)) (by omega)) (by omega)

/-- The common positive denominator can be omitted. The correction to the
    pooled recent occupancy is exactly drift times lag association. -/
theorem factor (c : Counts) :
    predicted c-pooled c = (now1 c-past1 c)*(fromOne c-fromZero c) := by
  unfold predicted pooled now1 now0 fromOne fromZero past1 past0
  grind

def sgn (z : Int) : Int := z.sign

theorem native_compare (z : Int) : sgn z=(if z<0 then -1 else if 0<z then 1 else 0) := by
  unfold sgn
  by_cases hn : z<0
  · simp [hn,Int.sign_eq_neg_one_of_neg hn]
  · by_cases hp : 0<z
    · simp [hn,hp,Int.sign_eq_one_of_pos hp]
    · have h : z=0 := by omega
      simp [h]

theorem sign_mul (x y : Int) : sgn (x*y)=sgn x * sgn y := Int.sign_mul x y

/-- Decoder implementation compares differences, never multiplies two large
    signed margins. Zero drift or zero association gives a neutral prediction. -/
def direction (c : Counts) := sgn (now1 c-past1 c) * sgn (fromOne c-fromZero c)

theorem direction_exact (c : Counts) : direction c=sgn (predicted c-pooled c) := by
  rw [factor,sign_mul,direction]

theorem bounds {a b n : Nat} (ha : a ≤ n) (hb : b ≤ n) (hn : n ≤ 1024) :
    (2*a+1)*(b+1) ≤ 2100225 := by
  have h := Nat.mul_le_mul (show 2*a+1≤2049 by omega) (show b+1≤1025 by omega)
  omega

end TSPred.SupportTransition
