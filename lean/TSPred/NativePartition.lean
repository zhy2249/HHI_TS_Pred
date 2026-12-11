module
public import Std

/-! Effective versus stored probability for the retrained HHI CABAC. Reuse the
    previously audited two-window integer update; its constants are identical here. -/
@[expose] public section
namespace TSPred.NativePartition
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
  induction y with
  | zero => have eq : x=0 := by omega
            simp [eq]
  | succ z ih =>
    by_cases atEnd : x=z+1
    · simp [atEnd]
    · have prior := ih (by omega : x ≤ z)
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


def raw (s : Model) :=
  let x := weight (s.weight/8)
  let y := weight (s.weight%8)
  (s.u0*x + s.u1*y)/(if x+y ≤ 32 then 32 else 64)

def setPartition (s : Model) (p : Nat) := {s with weight:=18, u0:=p, u1:=p}

def lps (p range : Nat) := (range*((if p < 16384 then p else 32767-p)/64))/512+1

theorem exact_effective (s : Model) (p : Nat) : raw (setPartition s p) = p := by
  simp [raw,setPartition,weight]
  omega

theorem exact_index (s : Model) (p : Nat) : index (setPartition s p) = p/64 := by
  simp [index,setPartition,weight]
  omega

/-- After the bin, update rewrites the synthetic effective states. Restoring only
    the weight recovers both stored windows and both effective windows exactly. -/
theorem exact_exit (s : Model) (p : Nat) (b : Bool) :
    {step (setPartition s p) b with weight:=s.weight} = step s b := by rfl

end TSPred.NativePartition
