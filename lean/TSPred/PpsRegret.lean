module
public import TSPred.MinimaxDomain

@[expose] public section
namespace TSPred.R8Minimax

/-- R8-11 first minimizes the full-support score, breaking ties as R8-17 does. -/
def rawWinner (cost : Nat → Nat) (xs : List Nat) (current : Nat) :=
  (candidates xs).foldl (better (total cost xs) (fun _ => 0) current) 0

theorem raw_min (cost : Nat → Nat) (xs : List Nat) (cur p : Nat) (mem : p ∈ candidates xs) :
    total cost xs (rawWinner cost xs cur) ≤ total cost xs p :=
  fold_le_member _ _ _ _ _ _ mem

theorem raw_feasible (cost : Nat → Nat) (xs : List Nat) (cur : Nat) :
    rawWinner cost xs cur ∈ candidates xs := by
  rcases List.mem_cons.mp (fold_member (total cost xs) (fun _ => 0) cur 0 (candidates xs)) with z | mem
  · unfold rawWinner
    rw [z]
    simp [candidates,List.mem_eraseDups]
  · exact mem

def saving (cost : Nat → Nat) (current raw a : Nat) : Nat :=
  cost (encodeLevel current a) - cost (encodeLevel raw a)

def maxSaving (cost : Nat → Nat) (current raw : Nat) (xs : List Nat) : Nat :=
  xs.foldr (fun a rest => max (saving cost current raw a) rest) 0

/-- C++ subtracts bestPositive from the gain in signed int64. -/
def rejectMargin (cost : Nat → Nat) (xs : List Nat) (current raw : Nat) : Int :=
  (total cost xs current : Int) - (total cost xs raw : Int) - (maxSaving cost current raw xs : Int)

def reject (cost : Nat → Nat) (h : R16.Hood) :=
  let xs := support h
  let current := canonical (max h.l h.u)
  if xs.length < 3 then select cost h
  else
    let raw := rawWinner cost xs current
    if raw != current && rejectMargin cost xs current raw ≤ 0 then 0 else raw

def ppsParent (delta : Int) : Nat := if 6 ≤ delta then 11 else 17

/-- EncLib's initial PPS field; offset is the offset of the chosen RPR PPS,
    or zero for the regular PPS. bdOffset is the SPS luma QP bit-depth offset. -/
def storedPpsDelta (qp : Int) (gop : Nat) (offset bdOffset : Int) : Int :=
  min 37 (max (-26+bdOffset) (qp - (if gop = 16 then 24 else 26) + offset))

/-- xWriteVlc writes floor(log2(payload)) zero bits then the binary payload.
    The zero-length suffix case (payload one) is the dedicated zero at xReadSvlc. -/
def svlcPayload (value : Int) : Nat :=
  if value ≤ 0 then 2*value.natAbs+1 else 2*value.natAbs

def readSvlcPayload (value : Nat) : Int :=
  if value % 2 = 1 then -(value/2 : Nat) else (value/2 : Nat)

theorem signed_pps_payload_roundtrip (value : Int) : readSvlcPayload (svlcPayload value) = value := by
  by_cases nonpos : value ≤ 0
  · have magnitude := Int.ofNat_natAbs_of_nonpos nonpos
    simp only [svlcPayload,nonpos,↓reduceIte,readSvlcPayload]
    split <;> omega
  · have magnitude := Int.natAbs_of_nonneg (Int.le_of_lt (Int.not_le.mp nonpos))
    simp only [svlcPayload,nonpos,↓reduceIte,readSvlcPayload]
    split <;> omega

theorem stored_pps_limits (qp : Int) (gop : Nat) (offset bdOffset : Int) (bd : bdOffset ≤ 63) :
    -26+bdOffset ≤ storedPpsDelta qp gop offset bdOffset ∧ storedPpsDelta qp gop offset bdOffset ≤ 37 := by
  unfold storedPpsDelta
  omega

theorem signaled_pps_parent (qp : Int) (gop : Nat) (offset bdOffset : Int) :
    ppsParent (readSvlcPayload (svlcPayload (storedPpsDelta qp gop offset bdOffset))) =
      ppsParent (storedPpsDelta qp gop offset bdOffset) := by rw [signed_pps_payload_roundtrip]

theorem regular_gop8_parent (q : Int) :
    ppsParent (storedPpsDelta q 8 0 12) = if q ≥ 32 then 11 else 17 := by
  simp only [ppsParent,storedPpsDelta,show ¬(8:Nat)=16 by decide,↓reduceIte]
  split <;> split <;> omega

theorem regular_gop16_parent (q : Int) :
    ppsParent (storedPpsDelta q 16 0 12) = if q ≥ 30 then 11 else 17 := by
  simp only [ppsParent,storedPpsDelta,↓reduceIte]
  split <;> split <;> omega

def ppsSelect (delta : Int) (cost : Nat → Nat) (h : R16.Hood) :=
  if ppsParent delta = 11 then reject cost h else select cost h

theorem pps_low (delta : Int) (hd : delta < 6) (cost : Nat → Nat) (h : R16.Hood) :
    ppsSelect delta cost h = select cost h := by simp [ppsSelect,ppsParent,Int.not_le.mpr hd]

theorem pps_high (delta : Int) (hd : 6 ≤ delta) (cost : Nat → Nat) (h : R16.Hood) :
    ppsSelect delta cost h = reject cost h := by simp [ppsSelect,ppsParent,hd]

private theorem saving_le_max (cost : Nat → Nat) (cur raw a : Nat) (xs : List Nat) (ha : a ∈ xs) :
    saving cost cur raw a ≤ maxSaving cost cur raw xs := by
  induction xs with
  | nil => simp at ha
  | cons x xs ih =>
    simp only [maxSaving,List.foldr_cons]
    rcases List.mem_cons.mp ha with eq | member
    · subst a
      exact Nat.le_max_left ..
    · exact Nat.le_trans (ih member) (Nat.le_max_right ..)

/-- A strictly positive native margin guarantees a strict improvement over
    Current for the full support and after deletion of each individual position. -/
theorem positive_survives_deletion (cost : Nat → Nat) (xs : List Nat) (cur raw : Nat)
    (pos : 0 < rejectMargin cost xs cur raw) :
    total cost xs raw < total cost xs cur ∧
    ∀ i, i < xs.length → total cost (xs.eraseIdx i) raw < total cost (xs.eraseIdx i) cur := by
  unfold rejectMargin at pos
  constructor
  · omega
  · intro i hi
    have hc := erase_loss cost xs cur i hi
    have hr := erase_loss cost xs raw i hi
    have bound := saving_le_max cost cur raw xs[i] xs (List.getElem_mem ..)
    unfold saving at bound
    omega

private theorem maxSaving_lt (cost : Nat → Nat) (cur raw : Nat) (xs : List Nat) (gain : Int)
    (pos : 0 < gain) (each : ∀ a ∈ xs, (saving cost cur raw a : Int) < gain) :
    (maxSaving cost cur raw xs : Int) < gain := by
  induction xs with
  | nil => simpa [maxSaving] using pos
  | cons a xs ih =>
    have head := each a (by simp)
    have tail := ih (fun x hx => each x (List.mem_cons_of_mem _ hx))
    change ((max (saving cost cur raw a) (maxSaving cost cur raw xs) : Nat) : Int) < gain
    omega

/-- For a non-Current raw winner, this is exactly the native R8-11 acceptance
    test. Repetitions are separate positions and the empty support is allowed. -/
theorem positive_iff_survives (cost : Nat → Nat) (xs : List Nat) (cur raw : Nat) :
    0 < rejectMargin cost xs cur raw ↔
    total cost xs raw < total cost xs cur ∧
    ∀ i, i < xs.length → total cost (xs.eraseIdx i) raw < total cost (xs.eraseIdx i) cur := by
  constructor
  · exact positive_survives_deletion cost xs cur raw
  · rintro ⟨full, deleted⟩
    let gain : Int := (total cost xs cur : Int) - (total cost xs raw : Int)
    have positive : 0 < gain := by dsimp [gain]; omega
    have bound := maxSaving_lt cost cur raw xs gain positive (by
      intro a ha
      obtain ⟨i,hi,rfl⟩ := List.getElem_of_mem ha
      have hc := erase_loss cost xs cur i hi
      have hr := erase_loss cost xs raw i hi
      have smaller := deleted i hi
      unfold saving
      dsimp [gain]
      omega)
    change 0 < gain - (maxSaving cost cur raw xs : Int)
    omega

theorem reject_sparse (cost : Nat → Nat) (h : R16.Hood) (s : (support h).length < 3) :
    reject cost h = select cost h := by simp [reject,s]

theorem reject_bound (cost : Nat → Nat) (h : R16.Hood) (limit : Nat) (legal : legalHood h limit) :
    reject cost h ≤ limit := by
  simp only [reject]
  split
  · exact selected_bound cost h limit legal
  · split
    · omega
    · exact candidate_le (support h) limit _ (fun x hx => legal x (List.mem_filter.mp hx).1) (raw_feasible ..)

theorem pps_legal_symbol (delta : Int) (cost : Nat → Nat) (h : R16.Hood) (limit a cutoff : Nat) (bdpcm : Bool)
    (legal : legalHood h limit) (ha : a ≤ limit) :
    R16.forward ⟨ppsSelect delta cost h,false⟩ a cutoff bdpcm ≤ limit := by
  apply R16.legal_symbol _ _ _ _ _ _ ha
  change ppsSelect delta cost h ≤ limit
  unfold ppsSelect
  split
  · exact reject_bound cost h limit legal
  · exact selected_bound cost h limit legal

private theorem maxSaving_le_total (cost : Nat → Nat) (xs : List Nat) (cur raw : Nat) :
    maxSaving cost cur raw xs ≤ total cost xs cur := by
  induction xs with
  | nil => simp [maxSaving,total]
  | cons a xs ih =>
    change max (saving cost cur raw a) (maxSaving cost cur raw xs) ≤ cost (encodeLevel cur a) + total cost xs cur
    unfold saving
    omega

theorem margin_int64 (cost : Nat → Nat) (xs : List Nat) (cur raw : Nat)
    (hc : total cost xs cur < 2^63) (hr : total cost xs raw < 2^63) :
    -(2^63 : Int) < rejectMargin cost xs cur raw ∧ rejectMargin cost xs cur raw < 2^63 := by
  have cap := maxSaving_le_total cost xs cur raw
  unfold rejectMargin
  omega

theorem cf10_margin_int64 (t : Table) (k cur raw : Nat) (xs : List Nat) (hk : k ≤ 8)
    (ht : tableWithin t 4294967295) (hc : cur ≤ 32768) (hr : raw ≤ 32768) (n : xs.length ≤ 5)
    (legal : ∀ a ∈ xs, a ≤ 32768) :
    -(2^63 : Int) < rejectMargin (cf10 t k 15) xs cur raw ∧
    rejectMargin (cf10 t k 15) xs cur raw < 2^63 :=
  margin_int64 _ _ _ _ (machine_score_bound t k cur xs hk ht hc n legal)
    (machine_score_bound t k raw xs hk ht hr n legal)

theorem pps_signed_reconstruction (delta : Int) (cost : Nat → Nat) (h : R16.Hood)
    (q : Int) (cutoff : Nat) (bdpcm : Bool) :
    let act : R16.Action := ⟨ppsSelect delta cost h,false⟩
    R16.withSign (decide (q < 0))
      (R16.inverse act (R16.joinMagnitude (R16.splitMagnitude (R16.forward act q.natAbs cutoff bdpcm) cutoff) cutoff)
        cutoff bdpcm) = q := R16.signed_reconstruction _ _ _ _

end TSPred.R8Minimax
