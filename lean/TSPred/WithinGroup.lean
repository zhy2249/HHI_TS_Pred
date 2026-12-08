module
public import TSPred.GroupParents

@[expose] public section
namespace TSPred.R8Minimax.WithinGroup
open GroupParents

/-- One regular nonzero coefficient in the third, chronological syntax pass.
    Ranks come from the two predictors. Amounts use the actual CF2/CF10 cutoff. -/
structure Entry where
  rank17 : Nat
  rank11 : Nat
  costs : Group
deriving Repr

def fromLevel (h : R16.Hood) (t : Table) (rice range level : Nat) (ten : Bool) : Entry :=
  let score := cf10 t rice range
  let a := encodeLevel (select score h) level
  let b := encodeLevel (reject score h) level
  let c := price ten t rice range
  ⟨a, b, ⟨c a, c b⟩⟩

def advance (state : Bool) (e : Entry) : Bool :=
  if e.rank17 = e.rank11 then state else decide (e.rank11 < e.rank17)

def decisions (state : Bool) : List Entry → List Bool
  | [] => []
  | e :: es => state :: decisions (advance state e) es

def pay (step : Bool → Entry → Bool) (state : Bool) : List Entry → Nat
  | [] => 0
  | e :: es => charge state e.costs + pay step (step state e) es

/-- Before the first rank disagreement has been coded, all policies that start
    in parent 17 and cannot first switch on equal ranks pay parent 17. -/
def reachable (seen : Bool) : List Entry → Nat
  | [] => 0
  | e :: es =>
    (if seen then min e.costs.minimax e.costs.reject else e.costs.minimax) +
    reachable (seen || e.rank17 != e.rank11) es

theorem bound (step : Bool → Entry → Bool)
    (quiet : ∀ e, e.rank17 = e.rank11 → step false e = false)
    (es : List Entry) (seen state : Bool) (init : seen = false → state = false) :
    reachable seen es ≤ pay step state es := by
  induction es generalizing seen state with
  | nil => simp [reachable, pay]
  | cons e es ih =>
    simp only [reachable, pay]
    apply Nat.add_le_add
    · cases seen with
      | false => simp [init rfl, charge]
      | true =>
        cases state <;> simp only [charge, Bool.false_eq_true, ↓reduceIte] <;> omega
    · apply ih
      intro h
      obtain ⟨hs, hr⟩ := Bool.or_eq_false_iff.mp h
      exact (init hs) ▸ quiet e (by simpa using hr)

theorem rank_bound (es : List Entry) : reachable false es ≤ pay advance false es :=
  bound advance (fun e h => by simp [advance, h]) es false false (fun _ => rfl)

theorem causal (past future : List Entry) (state : Bool) :
    (decisions state (past ++ future)).take past.length = decisions state past := by
  induction past generalizing state with
  | nil => simp [decisions]
  | cons e es ih => simp [decisions, ih]

theorem equal_prices (h : R16.Hood) (t : Table) (rice range level : Nat) (ten : Bool) :
    let e := fromLevel h t rice range level ten
    e.rank17 = e.rank11 → e.costs.minimax = e.costs.reject := by
  dsimp [fromLevel]
  intro eq
  rw [eq]

theorem chosen_inverse (h : R16.Hood) (t : Table) (rice range level : Nat) (state : Bool) :
    let score := cf10 t rice range
    let p := if state then reject score h else select score h
    decodeLevel p (encodeLevel p level) = level := by
  exact decode_encode _ _

end TSPred.R8Minimax.WithinGroup
