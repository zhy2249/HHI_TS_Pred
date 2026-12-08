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


/-- Hold the previous choice across groups where the completed prices agree. -/
def remember (state : Bool) (g : Group) :=
  if g.minimax = g.reject then state else next g

def runPolicy (step : Bool → Group → Bool) (start : Bool) : List Group → Nat
  | [] => 0
  | g::gs => charge start g + runPolicy step (step start g) gs

/-- The first non-tie is observed only after it has been coded. A clairvoyant
    decision on subsequent groups gives a lower bound for the stated policy class. -/
def afterFirst (seen : Bool) : List Group → Nat
  | [] => 0
  | g::gs => (if seen then min g.minimax g.reject else g.minimax) +
            afterFirst (seen || g.minimax != g.reject) gs

theorem history_bound (step : Bool → Group → Bool)
    (quiet : ∀ g : Group, g.minimax = g.reject → step false g = false)
    (gs : List Group) (seen state : Bool) (init : seen = false → state = false) :
    afterFirst seen gs ≤ runPolicy step state gs := by
  induction gs generalizing seen state with
  | nil => simp [afterFirst,runPolicy]
  | cons g gs ih =>
    simp only [afterFirst,runPolicy]
    apply Nat.add_le_add
    · cases seen with
      | false => simp [init rfl,charge]
      | true =>
        cases state <;> simp only [charge,Bool.false_eq_true,↓reduceIte] <;> omega
    · apply ih
      intro hn
      have none := (Bool.or_eq_false_iff.mp hn).1
      have equal : g.minimax = g.reject := by simpa using (Bool.or_eq_false_iff.mp hn).2
      rw [init none]
      exact quiet g equal

theorem remember_bound (gs : List Group) :
    afterFirst false gs ≤ runPolicy remember false gs :=
  history_bound remember (fun g eq => by simp [remember,eq]) gs false false (fun _ => rfl)

theorem previous_bound (gs : List Group) : afterFirst false gs ≤ paid false gs := by
  have fold (xs : List Group) (s : Bool) : runPolicy (fun _ => next) s xs = paid s xs := by
    induction xs generalizing s with
    | nil => rfl
    | cons g xs ih => simp [runPolicy,paid,ih]
  rw [← fold gs false]
  apply history_bound (fun _ => next) _ gs false false (fun _ => rfl)
  intro g same
  simp [next,same]

theorem hindsight_le_history (gs : List Group) (seen : Bool) : oracle gs ≤ afterFirst seen gs := by
  induction gs generalizing seen with
  | nil => simp [oracle,afterFirst]
  | cons g gs ih =>
    change min g.minimax g.reject + oracle gs ≤ _ + afterFirst _ gs
    apply Nat.add_le_add _ (ih _)
    cases seen <;> simp only [Bool.false_eq_true,↓reduceIte] <;> omega


/-- CF2/CF10 read UInt32 entries and add in int64 before subtracting prices.
    The full tail cost includes the same 15-bit limit and 2^15 scale as RateTable. -/
theorem price_bound (ten : Bool) (t : Table) (k a : Nat) (hk : k ≤ 8) (ha : a ≤ 32768)
    (ht : tableWithin t 4294967295) : price ten t k 15 a ≤ 2^35 := by
  cases ten with
  | true => exact cf10_bound t k a hk ha ht
  | false =>
    have gt := ht t.gt1 (by simp)
    have par := ht t.parity (by simp)
    have rice := rice_bound ((a-2)/2) k
    simp only [price,Bool.false_eq_true,↓reduceIte,cf2,bit]
    repeat' split
    all_goals omega

/-- Applies separately to each counterfactual price in a sampled group. -/
theorem aggregate_int64 (prices : List Nat) (n : prices.length ≤ 1024)
    (bound : ∀ p ∈ prices, p ≤ 2^35) : prices.sum < 2^63 := by
  have capped (xs : List Nat) (b : ∀ x ∈ xs, x ≤ 2^35) : xs.sum ≤ xs.length * 2^35 := by
    induction xs with
    | nil => simp
    | cons x xs ih =>
      have own := b x (by simp)
      have rest := ih (fun a ha => b a (by simp [ha]))
      simp only [List.sum_cons,List.length_cons,Nat.succ_mul]
      omega
  have h := capped prices bound
  omega

end TSPred.R8Minimax.GroupParents
