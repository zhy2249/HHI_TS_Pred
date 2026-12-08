module
public import TSPred.Minimax

@[expose] public section
namespace TSPred.R16.RiceCode
open R8Minimax

/-- leading one bits, presence of the following zero, then an unsigned suffix
    of exactly suffixWidth bits (including its low Rice bits). -/
structure Word where
  ones : Nat
  terminated : Bool
  suffixWidth : Nat
  suffixValue : Nat
deriving DecidableEq, Repr

def encode (k range x : Nat) : Word :=
  let w := 2^k
  let q := x/w
  if q < 5 then ⟨q,true,k,x%w⟩ else
    let cap := 32-5-range
    let j := min (Nat.log2 (q-5+1)) cap
    let terminated := decide (j < cap)
    ⟨5+j,terminated,if terminated then k+j else range,
      (q-5-(2^j-1))*w+x%w⟩

def decode (k : Nat) (v : Word) : Nat :=
  let q := if v.ones < 5 then v.ones else 2^(v.ones-5)+4
  q*2^k + v.suffixValue

def size (v : Word) := v.ones+(if v.terminated then 1 else 0)+v.suffixWidth

theorem roundtrip (k range x : Nat) : decode k (encode k range x) = x := by
  let q := x/2^k
  let cap := 32-5-range
  let j := min (Nat.log2 (q-5+1)) cap
  have whole : q*2^k+x%2^k = x := by simpa [q,Nat.add_comm,Nat.mul_comm] using Nat.mod_add_div x (2^k)
  by_cases short : q < 5
  · simpa [encode,decode,q,short] using whole
  · have enough : 2^j ≤ q-5+1 := (Nat.le_log2 (by omega)).mp (Nat.min_le_left _ _)
    have nonzero := Nat.two_pow_pos j
    have split : (2^j+4) + (q-5-(2^j-1)) = q := by omega
    change decode k (if q < 5 then _ else _) = x
    simp only [short,↓reduceIte,decode]
    change (if 5+j < 5 then 5+j else 2^(5+j-5)+4)*2^k + ((q-5-(2^j-1))*2^k + x%2^k) = x
    simp only [show ¬5+j<5 by omega,↓reduceIte,show 5+j-5=j by omega]
    rw [←Nat.add_assoc,←Nat.add_mul,split,whole]

theorem length_matches (k range x : Nat) : size (encode k range x) = riceLength x k range := by
  let q := x / 2^k
  let cap := 32-5-range
  change size (if q < 5 then _ else _) = (if q < 5 then _ else _)
  by_cases short : q < 5
  · simp [short,size]
  · have bpos : q-5+1 ≠ 0 := by omega
    have positive := Nat.two_pow_pos cap
    by_cases large : 2^cap-1 ≤ q-5
    · have h : cap ≤ Nat.log2 (q-5+1) := (Nat.le_log2 bpos).mpr (by omega)
      simp [short,large,cap,q,Nat.min_eq_right h,size]
    · have h : Nat.log2 (q-5+1) < cap := (Nat.log2_lt bpos).mpr (by omega)
      simp [short,large,cap,q,Nat.min_eq_left (Nat.le_of_lt h),h,size]
      omega

/-- On a legal TS input even the capped final suffix fits its allocated bits. -/
theorem suffix_fits (k range x : Nat) (legal : x ≤ 2^range) :
    (encode k range x).suffixValue < 2^(encode k range x).suffixWidth := by
  let w := 2^k
  let q := x/w
  let cap := 32-5-range
  let j := min (Nat.log2 (q-5+1)) cap
  have pos : 0 < w := Nat.two_pow_pos k
  have rm := Nat.mod_lt x pos
  by_cases short : q < 5
  · simpa [encode,short,q,w] using rm
  · have run : (encode k range x).ones = 5+j := by simp [encode,j,q,w,cap,short]
    have sw : (encode k range x).suffixWidth = if j < cap then k+j else range := by
      simp [encode,j,q,w,cap,short]
    rw [sw]
    split
    · rename_i below
      have heq : j = Nat.log2 (q-5+1) := by dsimp [j] at *; omega
      have top : q-5+1 < 2^(j+1) := by rw [heq]; exact Nat.lt_log2_self
      have nonzero := Nat.two_pow_pos j
      rw [Nat.pow_succ] at top
      have bound : q-5-(2^j-1)+1 ≤ 2^j := by omega
      have mul := Nat.mul_le_mul_right w bound
      rw [Nat.succ_mul] at mul
      have val : (encode k range x).suffixValue = (q-5-(2^j-1))*w+x%w := by
        simp [encode,j,q,w,cap,short]
      rw [val,Nat.pow_add,Nat.mul_comm (2^k)]
      change _ < 2^j*w
      omega
    · have inv := roundtrip k range x
      simp only [decode,run,show ¬5+j<5 by omega,↓reduceIte,show 5+j-5=j by omega] at inv
      have leading : 0 < (2^j+4)*2^k := Nat.mul_pos (Nat.succ_pos _) pos
      omega

/-- Value of the exact decoded EP word, including the zero separator except
    when the maximum prefix is reached. size retains any leading zero. -/
def packed (v : Word) :=
  ((2^v.ones-1) * (if v.terminated then 2 else 1)) * 2^v.suffixWidth + v.suffixValue

def bypassUp (k range cut : Nat) := if cut = 0 ∧ k = 1 ∧ 2 ≤ range then 2 else k

def regularDown (k cut : Nat) := if cut ≠ 0 ∧ k = 1 then 0 else k

def amplitudeStep (cut k : Nat) := (if cut = 0 then 1 else 2) * 2^k

theorem same_step (cut range : Nat) (normal : cut ≠ 0) (bits : 2 ≤ range) :
    amplitudeStep 0 (bypassUp 1 range 0) = amplitudeStep cut (bypassUp 1 range cut) ∧
    amplitudeStep 0 (regularDown 1 0) = amplitudeStep cut (regularDown 1 cut) := by
  simp [bypassUp,regularDown,amplitudeStep,normal,bits]

/-- Each group and each new cutoff starts with a zero difference. The signed
    accumulator is the cost of the lower k minus that of the native k. -/
def difference (k range : Nat) (past : List Nat) : Int :=
  ((past.map (fun x => size (encode (k-1) range x))).sum : Int) -
  ((past.map (fun x => size (encode k range x))).sum : Int)

def choose (k : Nat) (d : Int) := if d < 0 then k-1 else k

theorem update_difference (k range : Nat) (past : List Nat) (x : Nat) :
    difference k range (past ++ [x]) =
      difference k range past + (size (encode (k-1) range x) : Int) - size (encode k range x) := by
  simp [difference,List.sum_append]
  omega

theorem minimum_on_prefix (k range : Nat) (past : List Nat) :
    let len := fun i => (past.map (fun x => size (encode i range x))).sum
    len (choose k (difference k range past)) = min (len (k-1)) (len k) := by
  let len := fun i => (past.map (fun x => size (encode i range x))).sum
  change len (if (len (k-1) : Int) - len k < 0 then k-1 else k) = min (len (k-1)) (len k)
  by_cases low : (len (k-1) : Int) - len k < 0
  · simp [low,Nat.min_eq_left (show len (k-1) ≤ len k by omega)]
  · simp [low,Nat.min_eq_right (show len k ≤ len (k-1) by omega)]

end TSPred.R16.RiceCode
