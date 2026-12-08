module
public import TSPred.Minimax

@[expose] public section
namespace TSPred.R16.CF2Price
open R8Minimax

/-- Frozen inputs to one call of xGetCodedLevelTSPred for Current or R8-17.
    SignPrice already selects the actual source sign. Prices are Q15 integers.
    Lambda and errorScale contain the two native binary64 bit patterns. -/
structure Site where
  src : Nat
  scale : Nat
  qBits : Nat
  range : Nat
  predictor : Nat
  rice : Nat
  limited : Bool
  last : Bool
  signPrice : Nat
  sig : Nat × Nat
  gt1 : Nat × Nat
  parity : Nat × Nat
  lambda : UInt64
  errorScale : UInt64

def scaled (s : Site) := min (s.src*s.scale) (2^31-1-2^(s.qBits-1))
def levels (s : Site) := quantCandidates s.src s.scale s.qBits s.range ⟨s.predictor,false⟩

def riceBits (s : Site) (v : Nat) :=
  if s.limited then riceLength v s.rice s.range else
    let q := v/2^s.rice
    if q < 5 then q+1+s.rice else 6+s.rice+2*Nat.log2 (q-5+1)

/-- Four Q15 greater-than contexts for the existing two-pass branch. -/
structure GreaterFour where
  gt2 : Nat × Nat
  gt4 : Nat × Nat
  gt6 : Nat × Nat
  gt8 : Nat × Nat

/-- xGetICRateTS returns both the fractional rate and number of regular bins.
    A regular call with all four greater contexts is the original CF10 estimate. -/
def rate (s : Site) (regular : Bool) (a : Nat) (full : Option GreaterFour := none) : Nat × Nat :=
  if regular then
    let m := encodeLevel s.predictor a
    if m = 0 then (0,0)
    else if m = 1 then (s.signPrice+s.gt1.1,2)
    else
      let common := s.signPrice+s.gt1.2+bit s.parity ((m-2)%2==1)
      match full with
      | none => (common+32768*riceBits s ((m-2)/2),3)
      | some t =>
        let gt := gtFlag m 2 t.gt2 + gtFlag m 4 t.gt4 + gtFlag m 6 t.gt6 + gtFlag m 8 t.gt8
        let rem := if m ≥ 10 then 32768*riceBits s ((m-10)/2) else 0
        (common+gt+rem,3+min 4 (m/2))
  else (32768*((if a=0 then 0 else 1)+riceBits s a),0)

/-- Switching between the two regular price paths leaves ranks zero and one
    exactly unchanged, including their regular-bin charge. -/
theorem small_rank_price (s : Site) (a : Nat) (t : GreaterFour)
    (small : encodeLevel s.predictor a ≤ 1) :
    rate s true a (some t) = rate s true a none := by
  by_cases z : encodeLevel s.predictor a = 0
  · simp [rate,z]
  · have one : encodeLevel s.predictor a = 1 := by omega
    simp [rate,one]

/-- This is the original sequential debit when a CF2-priced winner is
    charged to a CF10 estimator for the next position. -/
theorem full_bins (s : Site) (a : Nat) (t : GreaterFour) :
    (rate s true a (some t)).2 =
      (rate s true a none).2 + min 4 (encodeLevel s.predictor a / 2) := by
  by_cases z : encodeLevel s.predictor a = 0
  · simp [rate,z]
  by_cases one : encodeLevel s.predictor a = 1
  · simp [rate,one]
  simp [rate,z,one]

/-- The signed 32-bit subtraction precedes conversion to binary64. Its square
    has the same representation for either sign of the integer difference. Check the
    shift and integer bounds separately before comparing native observations. -/
def distortion (s : Site) (a : Nat) : Float :=
  let diff := (absDiff (scaled s) (a*2^s.qBits)).toUInt64.toFloat
  diff * diff * Float.ofBits s.errorScale

def price (s : Site) (r : Nat) : Float := Float.ofBits s.lambda * r.toUInt64.toFloat

def initial (s : Site) (regular : Bool) (round : Nat) : Trial :=
  let bins := if regular && !s.last then 1 else 0
  if !s.last && round < 3 then
    let z := price s (if regular then s.sig.1 else 32768)
    ⟨0,(distortion s 0 + z).toBits,z.toBits,bins⟩
  else ⟨0,0x7fefffffffffffff,0,bins⟩

def trial (s : Site) (regular : Bool) (a : Nat) (full : Option GreaterFour := none) : Trial :=
  let (r,bins) := rate s regular a full
  let z := if s.last then (0 : Float) else price s (if regular then s.sig.2 else 32768)
  let cost := distortion s a + price s r
  ⟨a,(if regular then cost + z else cost).toBits,z.toBits,
    bins + if regular && !s.last then 1 else 0⟩

/-- Positive finite IEEE binary64 encodings are ordered by their unsigned
    bit pattern. Lower replaces the incumbent; equal retains the earlier trial. -/
def keepBest (earlier later : Trial) : Trial :=
  if later.costBits.toNat < earlier.costBits.toNat then later else earlier

def options (s : Site) (regular : Bool) (full : Option GreaterFour := none) : Trial × List Trial :=
  let qs := levels s
  let round := qs.headD 0
  (initial s regular round, if !s.last && round == 0 then [] else qs.map (fun a => trial s regular a full))

def winner (s : Site) (regular : Bool) (full : Option GreaterFour := none) : Trial :=
  let (first,rest) := options s regular full
  rest.foldl keepBest first

private theorem step_le (x y : Trial) :
    (keepBest x y).costBits.toNat ≤ x.costBits.toNat ∧
    (keepBest x y).costBits.toNat ≤ y.costBits.toNat := by
  unfold keepBest
  split <;> omega

private theorem fold_le (x : Trial) (xs : List Trial) :
    (xs.foldl keepBest x).costBits.toNat ≤ x.costBits.toNat := by
  induction xs generalizing x with
  | nil => simp
  | cons y ys ih =>
    exact Nat.le_trans (ih (keepBest x y)) (step_le x y).1

private theorem fold_le_member (x y : Trial) (xs : List Trial) (h : y ∈ xs) :
    (xs.foldl keepBest x).costBits.toNat ≤ y.costBits.toNat := by
  induction xs generalizing x with
  | nil => simp at h
  | cons z zs ih =>
    rcases List.mem_cons.mp h with h | h
    · subst z
      exact Nat.le_trans (fold_le (keepBest x y) zs) (step_le x y).2
    · exact ih (keepBest x z) h

theorem lowest_price (s : Site) (regular : Bool) (full : Option GreaterFour) (t : Trial)
    (h : t ∈ (options s regular full).1 :: (options s regular full).2) :
    (winner s regular full).costBits.toNat ≤ t.costBits.toNat := by
  rcases List.mem_cons.mp h with h | h
  · subst t; exact fold_le _ _
  · exact fold_le_member _ _ _ h

private theorem fold_from_list (x : Trial) (xs : List Trial) :
    xs.foldl keepBest x ∈ x :: xs := by
  induction xs generalizing x with
  | nil => simp
  | cons y ys ih =>
    have h := ih (keepBest x y)
    rcases List.mem_cons.mp h with h | h
    · simp only [List.foldl_cons]
      have first : keepBest x y = x ∨ keepBest x y = y := by
        unfold keepBest
        split <;> simp
      rcases first with ex | ey
      · exact List.mem_cons.mpr (Or.inl (h.trans ex))
      · exact List.mem_cons.mpr (Or.inr (List.mem_cons.mpr (Or.inl (h.trans ey))))
    · exact List.mem_cons.mpr (Or.inr (List.mem_cons.mpr (Or.inr h)))

theorem winner_is_offered (s : Site) (regular : Bool) (full : Option GreaterFour) :
    winner s regular full ∈ (options s regular full).1 :: (options s regular full).2 := fold_from_list _ _

theorem stable_tie (x y : Trial) (h : x.costBits = y.costBits) : keepBest x y = x := by
  simp [keepBest,h]

end TSPred.R16.CF2Price
