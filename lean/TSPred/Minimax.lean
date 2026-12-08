module
public import TSPred.Supported

@[expose] public section
namespace TSPred.R8Minimax

/-- Native CG-entry Q15 costs. The six ordered pairs are the costs of a zero/one bin. -/
structure Table where
  gt1 : Nat × Nat
  parity : Nat × Nat
  gt2 : Nat × Nat
  gt4 : Nat × Nat
  gt6 : Nat × Nat
  gt8 : Nat × Nat

def bit (pair : Nat × Nat) (one : Bool) := if one then pair.2 else pair.1
def gtFlag (a c : Nat) (pair : Nat × Nat) := if c ≤ a then bit pair (decide (c+2 ≤ a)) else 0

/-- COEF_REMAIN_BIN_REDUCTION is 5. floor(log2(code+1)) is the first prefix
    length for which code ≤ 2^(prefix+1)-2, exactly as in the native loop. -/
def riceLength (v rice range : Nat) : Nat :=
  let q := v / 2^rice
  if q < 5 then q + 1 + rice
  else
    let maxPrefix := 32 - 5 - range
    let code := q - 5
    if code ≥ 2^maxPrefix - 1 then 5 + maxPrefix + range
    else 5 + 2 * Nat.log2 (code+1) + rice + 1

def cf10 (t : Table) (rice range a : Nat) : Nat :=
  if a = 0 then 0 else
  if a = 1 then t.gt1.1 else
  t.gt1.2 + bit t.parity ((a-2)%2 == 1) + gtFlag a 2 t.gt2 + gtFlag a 4 t.gt4 +
    gtFlag a 6 t.gt6 + gtFlag a 8 t.gt8 +
    (if 10 ≤ a then 32768 * riceLength ((a-10)/2) rice range else 0)

def canonical (p : Nat) := if p ≤ 1 then 0 else p
def support (h : R16.Hood) := [h.l,h.u,h.d,h.ll,h.uu].filter (· != 0)
def candidates (xs : List Nat) := (0 :: xs.map canonical).eraseDups.mergeSort

def total (cost : Nat → Nat) (xs : List Nat) (p : Nat) :=
  (xs.map fun a => cost (encodeLevel p a)).sum

theorem erase_loss (cost : Nat → Nat) (xs : List Nat) (p i : Nat) (hi : i < xs.length) :
    total cost (xs.eraseIdx i) p + cost (encodeLevel p xs[i]) = total cost xs p := by
  induction xs generalizing i with
  | nil => simp at hi
  | cons a xs ih =>
    cases i with
    | zero => simp [total, Nat.add_comm]
    | succ i =>
      have h' : i < xs.length := by simpa using hi
      simpa [total, Nat.add_assoc] using congrArg (Nat.add (cost (encodeLevel p a))) (ih i h')

def tableWithin (t : Table) (bound : Nat) : Prop :=
  ∀ pair ∈ [t.gt1,t.parity,t.gt2,t.gt4,t.gt6,t.gt8], pair.1 ≤ bound ∧ pair.2 ≤ bound

private theorem bit_le (pair : Nat × Nat) (one : Bool) (b : Nat) (h : pair.1 ≤ b ∧ pair.2 ≤ b) :
    bit pair one ≤ b := by cases one <;> simp [bit, h]

private theorem flag_le (a c : Nat) (pair : Nat × Nat) (b : Nat) (h : pair.1 ≤ b ∧ pair.2 ≤ b) :
    gtFlag a c pair ≤ b := by
  unfold gtFlag
  split
  · exact bit_le _ _ _ h
  · omega

private theorem rice_bound (v k : Nat) : riceLength v k 15 ≤ 32 + 2*v + k := by
  have q := Nat.div_le_self v (2^k)
  have l := Nat.log2_le_self (v / 2^k - 5 + 1)
  dsimp only [riceLength]
  repeat' split
  all_goals omega

theorem cf10_bound (t : Table) (k a : Nat) (tk : k ≤ 8) (ta : a ≤ 32768)
    (ht : tableWithin t 4294967295) : cf10 t k 15 a ≤ 2^35 := by
  have h₁ := ht t.gt1 (by simp)
  have hp := bit_le t.parity ((a-2)%2 == 1) _ (ht _ (by simp))
  have h₂ := flag_le a 2 t.gt2 _ (ht _ (by simp))
  have h₄ := flag_le a 4 t.gt4 _ (ht _ (by simp))
  have h₆ := flag_le a 6 t.gt6 _ (ht _ (by simp))
  have h₈ := flag_le a 8 t.gt8 _ (ht _ (by simp))
  have hr := rice_bound ((a-10)/2) k
  unfold cf10
  repeat' split
  all_goals omega

private theorem sum_le_size (f : Nat → Nat) (xs : List Nat) (p b : Nat)
    (hf : ∀ a ∈ xs, f (encodeLevel p a) ≤ b) : total f xs p ≤ xs.length * b := by
  induction xs with
  | nil => simp [total]
  | cons a xs ih =>
    have ha := hf a (by simp)
    have hh := ih (fun x hx => hf x (by simp [hx]))
    simpa [total,Nat.succ_mul,Nat.add_comm] using Nat.add_le_add hh ha

/-- UInt32 context entries, the five original observations and the legal
    signed 15-bit magnitude range suffice for the native signed int64 scores. -/
theorem machine_score_bound (t : Table) (k p : Nat) (xs : List Nat) (hk : k ≤ 8)
    (ht : tableWithin t 4294967295) (hp : p ≤ 32768) (n : xs.length ≤ 5)
    (legal : ∀ a ∈ xs, a ≤ 32768) : total (cf10 t k 15) xs p < 2^63 := by
  have h := sum_le_size (cf10 t k 15) xs p (2^35) (fun a ha => by
    apply cf10_bound t k _ hk _ ht
    have bound := legal a ha
    unfold encodeLevel
    repeat' split
    all_goals omega)
  omega

/-- Delete a position, including a repeated position. Keep the original candidate
    set in every scenario, even after deleting its only supporting observation. -/
def scenarios (xs : List Nat) := xs :: (List.range xs.length).map xs.eraseIdx
def scenarioMin (cost : Nat → Nat) (xs ps : List Nat) : Nat :=
  ps.foldl (fun best p => min best (total cost xs p)) (total cost xs 0)
def regret (cost : Nat → Nat) (xs : List Nat) (p : Nat) : Nat :=
  let ps := candidates xs
  (scenarios xs).foldl (fun worst s => max worst (total cost s p - scenarioMin cost s ps)) 0

def tieRank (current p : Nat) := if p = current then 0 else if p = 0 then 1 else 2
def better (risk score : Nat → Nat) (current a b : Nat) : Nat :=
  if risk b < risk a ∨ (risk b = risk a ∧
      (score b < score a ∨ (score b = score a ∧
      (tieRank current b < tieRank current a ∨ (tieRank current b = tieRank current a ∧ b < a)))))
  then b else a

def winner (cost : Nat → Nat) (xs : List Nat) (current : Nat) :=
  (candidates xs).foldl (better (regret cost xs) (total cost xs) current) 0

def select (cost : Nat → Nat) (h : R16.Hood) :=
  let xs := support h
  let current := canonical (max h.l h.u)
  if xs.length < 3 then
    if xs.length = 2 ∧ h.l > 0 ∧ h.u > 0 then current else 0
  else winner cost xs current

private theorem step_left (r s : Nat → Nat) (c a b : Nat) :
    r (better r s c a b) ≤ r a := by
  unfold better
  split <;> omega

private theorem step_right (r s : Nat → Nat) (c a b : Nat) :
    r (better r s c a b) ≤ r b := by
  unfold better
  split <;> omega

private theorem fold_le_start (r s : Nat → Nat) (c a : Nat) (ps : List Nat) :
    r (ps.foldl (better r s c) a) ≤ r a := by
  induction ps generalizing a with
  | nil => simp
  | cons b bs ih => exact Nat.le_trans (ih _) (step_left r s c a b)

private theorem fold_le_member (r s : Nat → Nat) (c a p : Nat) (ps : List Nat) (hp : p ∈ ps) :
    r (ps.foldl (better r s c) a) ≤ r p := by
  induction ps generalizing a with
  | nil => simp at hp
  | cons b bs ih =>
    rcases List.mem_cons.mp hp with h | h
    · subst p
      exact Nat.le_trans (fold_le_start r s c _ bs) (step_right r s c a b)
    · exact ih _ h

private theorem fold_member (r s : Nat → Nat) (c a : Nat) (ps : List Nat) :
    ps.foldl (better r s c) a ∈ a :: ps := by
  induction ps generalizing a with
  | nil => simp
  | cons b bs ih =>
    have h := ih (better r s c a b)
    rcases List.mem_cons.mp h with e | e
    · change bs.foldl (better r s c) (better r s c a b) ∈ a :: b :: bs
      rw [e]
      unfold better
      split <;> simp
    · exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ e)

theorem dense_feasible (cost : Nat → Nat) (h : R16.Hood) (dense : 3 ≤ (support h).length) :
    select cost h ∈ candidates (support h) := by
  simp only [select, Nat.not_lt.mpr dense, ↓reduceIte, winner]
  rcases List.mem_cons.mp (fold_member (regret cost (support h)) (total cost (support h))
    (canonical (max h.l h.u)) 0 (candidates (support h))) with z | member
  · rw [z]
    simp [candidates, List.mem_eraseDups]
  · exact member

private theorem min_fold_start (f : Nat → Nat) (ps : List Nat) (a : Nat) :
    ps.foldl (fun best p => min best (f p)) a ≤ a := by
  induction ps generalizing a with
  | nil => simp
  | cons b bs ih => exact Nat.le_trans (ih _) (Nat.min_le_left ..)

theorem scenario_min_le (cost : Nat → Nat) (xs ps : List Nat) (p : Nat) (member : p ∈ ps) :
    scenarioMin cost xs ps ≤ total cost xs p := by
  unfold scenarioMin
  generalize total cost xs 0 = a
  induction ps generalizing a with
  | nil => simp at member
  | cons b bs ih =>
    rcases List.mem_cons.mp member with h | h
    · subst p
      exact Nat.le_trans (min_fold_start _ bs _) (Nat.min_le_right ..)
    · exact ih h _

/-- The dense branch minimizes maximum excess Q15 cost over these full and
    leave-one-position-out scenarios and the public P0 candidate set. -/
theorem selected_minimax (cost : Nat → Nat) (h : R16.Hood) (p : Nat)
    (dense : 3 ≤ (support h).length) (member : p ∈ candidates (support h)) :
    regret cost (support h) (select cost h) ≤ regret cost (support h) p := by
  simp only [select, Nat.not_lt.mpr dense, ↓reduceIte, winner]
  exact fold_le_member _ _ _ _ _ _ member

theorem decoded_magnitude (cost : Nat → Nat) (h : R16.Hood) (a : Nat) :
    decodeLevel (select cost h) (encodeLevel (select cost h) a) = a := decode_encode ..

def onlyDirect (h : R16.Hood) : Prop :=
  0 < h.l ∧ 0 < h.u ∧ h.d = 0 ∧ h.ll = 0 ∧ h.uu = 0

instance (h : R16.Hood) : Decidable (onlyDirect h) := by unfold onlyDirect; infer_instance

def selectSparseMin (cost : Nat → Nat) (h : R16.Hood) :=
  if onlyDirect h then canonical (min h.l h.u) else select cost h

/-- Exact two-axis branch using the original five positions. -/
theorem sparse_min_value (cost : Nat → Nat) (h : R16.Hood) (s : onlyDirect h) :
    selectSparseMin cost h = canonical (min h.l h.u) := by simp [selectSparseMin,s]

theorem sparse_min_equiv_else (cost : Nat → Nat) (h : R16.Hood) (s : ¬onlyDirect h) :
    selectSparseMin cost h = select cost h := by simp [selectSparseMin,s]

theorem sparse_min_dense (cost : Nat → Nat) (h : R16.Hood) (dense : 3 ≤ (support h).length) :
    selectSparseMin cost h = select cost h := by
  apply sparse_min_equiv_else
  rintro ⟨hl,hu,hd,hll,huu⟩
  simp [support,hd,hll,huu,Nat.ne_of_gt hl,Nat.ne_of_gt hu] at dense

theorem sparse_min_minimax (cost : Nat → Nat) (h : R16.Hood) (p : Nat)
    (dense : 3 ≤ (support h).length) (member : p ∈ candidates (support h)) :
    regret cost (support h) (selectSparseMin cost h) ≤ regret cost (support h) p := by
  rw [sparse_min_dense cost h dense]
  exact selected_minimax cost h p dense member

theorem sparse_min_roundtrip (cost : Nat → Nat) (h : R16.Hood) (a : Nat) :
    decodeLevel (selectSparseMin cost h) (encodeLevel (selectSparseMin cost h) a) = a :=
  decode_encode ..

end TSPred.R8Minimax
