module
public import TSPred.OnlineOdds
public import TSPred.ReducedSignCost

@[expose] public section
namespace TSPred.DecoderEntropy

/-- Difference formed after converting two ordered signed 64-bit scores
    to unsigned words. The gap fits even at the opposite signed limits. -/
theorem gap_exact (a b : Int) (lo : -(2^63) ≤ b) (ordered : b ≤ a) (hi : a < 2^63) :
    ((a % 2^64 - b % 2^64) % 2^64).toNat = (a-b).toNat := by
  omega

def massRow (mantissa : Nat → Nat) (i : Nat) :=
  let octave := (i+127)/128
  let m := mantissa ((128-i%128)%128)
  if octave=0 then m else (m+2^(octave-1))/2^octave

def mass (mantissa : Nat → Nat) (gap : Nat) :=
  if gap ≥ 25*32768 then 0 else massRow mantissa ((gap+128)/256)

theorem table_index (d : Nat) (h : d<25*32768) :
    (d+128)/256 ≤ 3200 ∧ ((d+128)/256+127)/128 ≤ 25 := by omega

theorem mass_exact (m : Nat → Nat) (d : Nat) : mass m d = OnlineOdds.scaled m d := by rfl

/-- Each lane of the byte equality comparison produces 0xff for zero,
    0x00 otherwise. movemask keeps its top bit, then xor inverts it. -/
def occupied (x : BitVec 8) := !(if x==0 then (0xff : BitVec 8) else 0).getLsbD 7

theorem cmp_lane (x : BitVec 8) : occupied x = decide (x ≠ 0) := by
  by_cases h : x=0#8 <;> simp [occupied,h]

def packed (grid : Nat → BitVec 8) (count i : Nat) :=
  if i<count/16*16 then occupied (grid (i/16*16+i%16)) else decide (i<count ∧ grid i≠0)

theorem packed_bit (grid : Nat → BitVec 8) (count i : Nat) :
    packed grid count i = decide (i<count ∧ grid i≠0) := by
  unfold packed
  split
  · rw [cmp_lane,show i/16*16+i%16=i by omega]
    simp [show i<count by omega]
  · rfl

/-- The last vector load and its highest output bit remain inside the
    current row and 64-bit destination even when the row ends mid-word. -/
theorem complete_load (count i : Nat) (bound : count ≤ 64) (lane : i < count/16*16) :
    i/16*16+16 ≤ count ∧ i/16*16+15 < 64 ∧ i%16 < 16 := by omega

theorem scalar_tail (count i : Nat) (bound : count ≤ 64) (tail : count/16*16 ≤ i) (valid : i<count) :
    i < 64 ∧ count-i < 16 := by omega

/-- getBestPattern returns the low eight bits of the minimum word. These
    identify which half contains that minimum, even if the losses tie. -/
def pair (a b middle : Nat) :=
  let best := min a b
  (best, if best%256 < middle then b else a)

theorem opposite_half (a b mid : Nat) (left : a%256<mid) (right : mid≤b%256) :
    pair a b mid = (min a b,max a b) := by
  unfold pair
  by_cases order : a≤b
  · simp [Nat.min_eq_left order,Nat.max_eq_right order,left]
  · have h : b≤a := by omega
    simp [Nat.min_eq_right h,Nat.max_eq_left h,show ¬b%256<mid by omega]

/-- For the sign prefix [start,start+2*half), the scan of the alternate
    half is disjoint from the cached winner and never exceeds the prefix. -/
theorem scan_bounds (start half winner : Nat) (lower : start ≤ winner)
    (upper : winner < start+2*half) (capacity : start+2*half ≤ 256) :
    let first := if winner < start+half then start+half else start
    start ≤ first ∧ first+half ≤ start+2*half ∧ first+half ≤ 256 ∧
    ((start ≤ winner ∧ winner < first) ∨ (first+half ≤ winner ∧ winner < start+2*half)) := by
  dsimp only
  split <;> omega

end TSPred.DecoderEntropy
