module
public import TSPred.PricePolarity
import Mathlib.Tactic.SplitIfs
import Mathlib.Data.Nat.Init

@[expose] public section
namespace TSPred.R17.PrefixProbability

/-- Corresponds to the two stored and two effective 15-bit probability states.
    Rate, weight and offsets are the packed bytes from the native context. -/
structure Model where
  s0 : Nat
  s1 : Nat
  u0 : Nat
  u1 : Nat
  rate : Nat
  weight : Nat
  off0 : Nat
  off1 : Nat
  deriving Repr, DecidableEq, BEq, Inhabited

def window (x shift : Nat) (b : Bool) :=
  x - x / 2^shift + if b then 32767 / 2^shift else 0

private theorem floor_gap (x y k : Nat) (hk : 0 < k) (le : x ≤ y) :
    x + y/k ≤ y + x/k := by
  induction y,le using Nat.le_induction with
  | base => exact Nat.le_refl _
  | succ z _ ih =>
    have step : (z+1)/k ≤ (z+k)/k := Nat.div_le_div_right (by omega)
    rw [Nat.add_div_right z hk] at step
    omega

/-- The masks in this build are 0x7fff. Neither a state shift nor the two
    unsigned updates need wraparound, including when the source bin is 1. -/
theorem update_bound (x shift : Nat) (b : Bool) (ok : x ≤ 32767) :
    window x shift b ≤ 32767 := by
  have k : 0 < 2^shift := Nat.two_pow_pos shift
  have diff := floor_gap x 32767 _ k ok
  have small := Nat.div_le_self x (2^shift)
  cases b
  · exact Nat.le_trans (Nat.sub_le x (x/2^shift)) ok
  · simp only [window,↓reduceIte]
    omega

def step (s : Model) (b : Bool) : Model :=
  let offset := if b then s.off1 else s.off0
  let r0 := s.rate / 16
  let r1 := s.rate % 16
  { s with
    s0 := window s.s0 r0 b
    s1 := window s.s1 r1 b
    u0 := window s.s0 (max 2 (r0 + offset/16 - 7)) b
    u1 := window s.s1 (max 2 (r1 + offset%16 - 7)) b }

def weight : Nat → Nat
  | 0 => 10 | 1 => 12 | 2 => 16 | 3 => 20 | _ => 22

def index (s : Model) : Nat :=
  let x := weight (s.weight/8)
  let y := weight (s.weight%8)
  (s.u0*x + s.u1*y) / (if x+y ≤ 32 then 2048 else 4096)

private theorem weight_bound (n : Nat) : weight n ≤ 22 := by
  unfold weight
  split <;> decide

theorem index_bound (s : Model) (a : s.u0 ≤ 32767) (b : s.u1 ≤ 32767) :
    index s < 512 := by
  have l := weight_bound (s.weight/8)
  have u := weight_bound (s.weight%8)
  have lo := Nat.mul_le_mul_right (weight (s.weight/8)) a
  have hi := Nat.mul_le_mul_right (weight (s.weight%8)) b
  simp only [index]
  split <;> omega

def pricesAt (s : Model) (table : Array (Nat × Nat)) : Nat × Nat := table[index s]!

/-- Both sides observe the same pre-bin probability pair. They advance the
    probability with the coded error, but the spatial state with the raw flag. -/
def encode (s : Model) (d : Bound) (table : Array (Nat × Nat)) (g par : Bool) :=
  let label := PricePolarity.polarity d (pricesAt s table)
  let error := flip label g
  (error,step s error,accept d g par)

def decode (s : Model) (d : Bound) (table : Array (Nat × Nat)) (error par : Bool) :=
  let label := PricePolarity.polarity d (pricesAt s table)
  let g := flip label error
  (g,step s error,accept d g par)

theorem price_synchrony (s : Model) (d : Bound) (table : Array (Nat × Nat)) (g par : Bool) :
    let code := encode s d table g par
    decode s d table code.1 par = (g,code.2.1,code.2.2) := by
  simp [encode,decode,involution]

end TSPred.R17.PrefixProbability
