module
public import TSPred.Minimax

@[expose] public section
namespace TSPred.R16.RiceTail

def exchange (a b x : Nat) := if x = a then b else if x = b then a else x

private theorem exchange_twice (a b x : Nat) : exchange a b (exchange a b x) = x := by
  unfold exchange
  grind

def base (cutoff : Nat) := if cutoff = 0 then 1 else 0

/-- The two partners share the low Rice bits. Use the smaller limit for both
    signs and leave a truncated top bucket unpaired at the affected residues. -/
def atResidue (width pred start limit residue value : Nat) :=
  let low := start * width + residue
  let high := pred * width + residue
  if pred ≤ start ∨ limit < high then value else exchange low high value

def permute (rice pred cut limit value : Nat) :=
  let width := 2^rice
  atResidue width pred (base cut) limit (value % width) value

private theorem same_residue (w pred start limit x : Nat) :
    atResidue w pred start limit (x%w) x % w = x % w := by
  unfold atResidue exchange
  dsimp
  split
  · rfl
  · split <;> (try split) <;> simp [Nat.add_mod]

theorem involutive (rice pred cut lim x : Nat) :
    permute rice pred cut lim (permute rice pred cut lim x) = x := by
  unfold permute
  dsimp only
  rw [same_residue]
  unfold atResidue
  dsimp only
  split <;> simp [exchange_twice]

theorem maps_within (rice pred cut lim x : Nat) (legal : x ≤ lim) :
    permute rice pred cut lim x ≤ lim := by
  unfold permute atResidue exchange
  dsimp only
  split
  · exact legal
  · rename_i active
    have bound := Nat.mul_le_mul_right (2^rice) (show base cut ≤ pred by omega)
    split <;> (try split) <;> omega

private theorem zero_fixed (rice pred lim : Nat) : permute rice pred 0 lim 0 = 0 := by
  have positive : 0 < 2^rice := Nat.two_pow_pos rice
  simp only [permute,base,↓reduceIte,Nat.zero_mod,atResidue,Nat.one_mul,Nat.add_zero]
  split
  · rfl
  · rename_i active
    have high : 0 < pred * 2^rice := Nat.mul_pos (by omega) positive
    simp [exchange,show 0 ≠ 2^rice by omega,show 0 ≠ pred*2^rice by omega]

theorem preserves_zero (rice pred lim x : Nat) :
    permute rice pred 0 lim x = 0 ↔ x = 0 := by
  constructor
  · intro eq
    have inv := involutive rice pred 0 lim x
    rw [eq,zero_fixed] at inv
    exact inv.symm
  · rintro rfl
    exact zero_fixed ..

structure History where
  cutoff : Nat := 11
  last : Option Nat := none
  older : Option Nat := none
deriving DecidableEq, Repr

def predictor (s : History) (cut : Nat) (repeated : Bool) :=
  if s.cutoff = cut && (!repeated || s.last == s.older) then s.last.getD 0 else 0

def advance (s : History) (cut rice original : Nat) : History :=
  ⟨cut,some (original/2^rice),if s.cutoff = cut then s.last else none⟩

def limit (range cut prefixValue : Nat) :=
  if cut = 0 then 2^range-1 else (2^range-1-prefixValue)/2

def encodeStep (s : History) (repeated : Bool) (rice cut lim x : Nat) :=
  (permute rice (predictor s cut repeated) cut lim x,advance s cut rice x)

def decodeStep (s : History) (repeated : Bool) (rice cut lim wire : Nat) :=
  let x := permute rice (predictor s cut repeated) cut lim wire
  (x,advance s cut rice x)

theorem step_roundtrip (s : History) (repeated : Bool) (rice cut lim x : Nat) :
    let encoded := encodeStep s repeated rice cut lim x
    decodeStep s repeated rice cut lim encoded.1 = (x,encoded.2) := by
  simp [encodeStep,decodeStep,involutive]

/-- The actual first and second pass prefix, optional third-pass payload and
    original R8 magnitude permutation. The no-EP path leaves history untouched. -/
theorem recovered_magnitude (s : History) (repeated : Bool) (rice range cut pred a : Nat) :
    let m := if cut = 0 then a else encodeLevel pred a
    let parts := splitMagnitude m cut
    let recovered := parts.2.map (fun r =>
      let bound := limit range cut parts.1
      let encoded := encodeStep s repeated rice cut bound r
      (decodeStep s repeated rice cut bound encoded.1).1)
    let q := joinMagnitude (parts.1,recovered) cut
    (if cut = 0 then q else decodeLevel pred q) = a := by
  simp only [step_roundtrip]
  by_cases zero : cut = 0
  · subst cut
    simp [splitMagnitude,joinMagnitude]
  · simp [zero]
    change decodeLevel pred (joinMagnitude (splitMagnitude (encodeLevel pred a) cut) cut) = a
    rw [join_split,decode_encode]

end TSPred.R16.RiceTail
