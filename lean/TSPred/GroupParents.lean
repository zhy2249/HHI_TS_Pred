module
public import TSPred.BinaryParents

@[expose] public section
namespace TSPred.R8Minimax.GroupParents

/-- Same RateTable as CF10. The cutoff-2 coding path skips greater-X regular
    flags after gt1/parity and pays the Rice tail even for rank two. -/
def cf2 (t : Table) (rice range a : Nat) : Nat :=
  if a = 0 then 0 else if a = 1 then t.gt1.1 else
    t.gt1.2 + bit t.parity ((a-2)%2 == 1) + 32768 * riceLength ((a-2)/2) rice range

def price (ten : Bool) (t : Table) (rice range a : Nat) :=
  if ten then cf10 t rice range a else cf2 t rice range a

/-- Totals include every regular nonzero observation of the completed CG.
    Empty, BDPCM and all-bypass CGs have (0,0) in this fixed-q comparison. -/
structure Group where
  minimax : Nat
  reject : Nat
deriving DecidableEq, Repr

def next (g : Group) := decide (g.reject < g.minimax)
def charge (useReject : Bool) (g : Group) := if useReject then g.reject else g.minimax
def oracle (gs : List Group) := (gs.map fun g => min g.minimax g.reject).sum

def choices (start : Bool) : List Group → List Bool
  | [] => []
  | g::gs => start :: choices (next g) gs

def paid (start : Bool) : List Group → Nat
  | [] => 0
  | g::gs => charge start g + paid (next g) gs

/-- Which parent handles a group depends only on the preceding completed prefix. -/
theorem causal (past future : List Group) (start : Bool) :
    (choices start (past ++ future)).take past.length = choices start past := by
  induction past generalizing start with
  | nil => simp [choices]
  | cons x xs ih => simp [choices,ih]

theorem previous_group (a b : Group) (gs : List Group) (start : Bool) :
    choices start (a::b::gs) = start :: decide (a.reject < a.minimax) :: choices (next b) gs := rfl

theorem reset_and_tie (b : Group) (gs : List Group) (x : Nat) :
    choices false (⟨x,x⟩::b::gs) = false :: false :: choices (next b) gs := by
  simp [choices,next]

/-- Best hindsight choice in the two-parent fixed-q price domain is a lower
    bound on the price actually paid by the preceding-group rule. -/
theorem oracle_le (gs : List Group) (start : Bool) : oracle gs ≤ paid start gs := by
  induction gs generalizing start with
  | nil => simp [oracle,paid]
  | cons g gs ih =>
    change min g.minimax g.reject + oracle gs ≤ charge start g + paid (next g) gs
    apply Nat.add_le_add _ (ih _)
    cases start <;> simp only [charge, Bool.false_eq_true, ↓reduceIte] <;> omega

theorem oracle_le_static (gs : List Group) (useReject : Bool) :
    oracle gs ≤ (gs.map (charge useReject)).sum := by
  induction gs with
  | nil => simp [oracle]
  | cons g gs ih =>
    change min g.minimax g.reject + oracle gs ≤ charge useReject g + _
    apply Nat.add_le_add _ ih
    cases useReject <;> simp only [charge, Bool.false_eq_true, ↓reduceIte] <;> omega

/-- Switching from cheaper previous groups does not guarantee a saving on the
    next group, even with perfect access to both previous prices. -/
theorem counterexample :
    paid false [⟨9,1⟩,⟨1,9⟩] > ([⟨9,1⟩,⟨1,9⟩].map (charge false)).sum := by decide

end TSPred.R8Minimax.GroupParents
