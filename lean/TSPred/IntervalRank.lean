module
public import Std

/-! R20. Positive magnitude ordering for two causal TS neighbours and a zero prior.
    Zero and values above the common positive entropy limit are fixed points. -/
@[expose] public section
namespace TSPred.IntervalRank

def gap (a b : Nat) := (a-b)+(b-a)

def energy (l u a : Nat) := a + gap a l + gap a u

/-- Clamping a neighbour to the positive alphabet adds only a constant to energy. -/
def clamp (limit a : Nat) := min limit (max 1 a)

theorem clamp_gap {limit a : Nat} (lo : 1 ≤ a) (hi : a ≤ limit) (v : Nat) :
    gap a v = gap a (clamp limit v) + gap v (clamp limit v) := by
  unfold gap clamp
  omega

/-- With sorted endpoints m and h, the right arm has unit slope up to h,
    then slope three. The left arm has slope one and comes first at equal cost. -/
def rightEnergy (span t : Nat) := t + 2 * (t-span)

theorem arm_energy {m h a : Nat} (sorted : m ≤ h) :
    energy m h a = energy m h m +
      (if a ≤ m then m-a else rightEnergy (h-m) (a-m)) := by
  unfold energy gap rightEnergy
  split <;> omega

def rightBelow (span budget : Nat) := min span budget + (budget-span)/3

theorem right_count {s d t : Nat} : rightEnergy s t ≤ d ↔ t ≤ rightBelow s d := by
  unfold rightEnergy rightBelow
  omega

/-- First k positions AFTER the unique minimum, with infinitely long arms. -/
def freeRight (s k : Nat) :=
  if k ≤ 2*s then k/2 else s+(k-2*s)/4

/-- Clip the merged arms to the actual finite alphabet. -/
def nRight (left right span k : Nat) :=
  max (k-left) (min right (freeRight span k))

def rank (limit m h a : Nat) :=
  if a = 0 ∨ limit < a then a
  else if a ≤ m then
    let d := m-a
    (d+min (limit-m) (rightBelow (h-m) (d-1)))+1
  else
    let t := a-m
    (t+min (m-1) (rightEnergy (h-m) t))+1

def unrank (limit m h r : Nat) :=
  if r = 0 ∨ limit < r then r
  else if r = 1 then m
  else
    let k := r-1
    let nr := nRight (m-1) (limit-m) (h-m) k
    if nRight (m-1) (limit-m) (h-m) (k-1) < nr then m+nr
    else m-(k-nr)

theorem rank_bounds {limit m h a : Nat} (lo : 0 < m) (mid : m ≤ h) (hi : h ≤ limit)
    (apos : 0 < a) (legal : a ≤ limit) : 0 < rank limit m h a ∧ rank limit m h a ≤ limit := by
  unfold rank
  simp only [show ¬ (a = 0 ∨ limit < a) by omega, ↓reduceIte]
  split <;> (try dsimp only) <;> omega

private theorem free_left (s d : Nat) (pos : 0 < d) :
    freeRight s (d+rightBelow s (d-1)) = rightBelow s (d-1) ∧
    freeRight s (d+rightBelow s (d-1)-1) = rightBelow s (d-1) := by
  unfold freeRight rightBelow
  split <;> split <;> omega

private theorem free_right (s t : Nat) (pos : 0 < t) :
    freeRight s (t+rightEnergy s t) = t ∧ freeRight s (t+rightEnergy s t-1) = t-1 := by
  unfold freeRight rightEnergy
  split <;> split <;> omega

private theorem clipped_left (L R s d : Nat) (pos : 0 < d) (legal : d ≤ L) :
    let nr := min R (rightBelow s (d-1))
    nRight L R s (d+nr) = nr ∧ nRight L R s (d+nr-1) = nr := by
  have hf := free_left s d pos
  simp only [nRight]
  by_cases bound : rightBelow s (d-1) ≤ R
  · simp only [Nat.min_eq_right bound]
    omega
  · simp only [Nat.min_eq_left (by omega : R ≤ rightBelow s (d-1))]
    unfold freeRight rightBelow at *
    split <;> split <;> omega

private theorem clipped_right (L R s t : Nat) (pos : 0 < t) (legal : t ≤ R) :
    let nl := min L (rightEnergy s t)
    nRight L R s (t+nl) = t ∧ nRight L R s (t+nl-1) = t-1 := by
  have hf := free_right s t pos
  simp only [nRight]
  by_cases bound : rightEnergy s t ≤ L
  · simp only [Nat.min_eq_right bound]
    omega
  · simp only [Nat.min_eq_left (by omega : L ≤ rightEnergy s t)]
    unfold freeRight rightEnergy at *
    split <;> split <;> omega

theorem decode_encode {limit m h : Nat} (lo : 0 < m) (mid : m ≤ h) (hi : h ≤ limit) (a : Nat) :
    unrank limit m h (rank limit m h a) = a := by
  by_cases out : a = 0 ∨ limit < a
  · simp [rank,unrank,out]
  have bounds := rank_bounds lo mid hi (by omega : 0 < a) (by omega : a ≤ limit)
  have rout : ¬ (rank limit m h a = 0 ∨ limit < rank limit m h a) := by omega
  by_cases center : a = m
  · subst a
    simp [rank,unrank,out,rightBelow] <;> omega
  have rn : rank limit m h a ≠ 1 := by
    unfold rank
    simp only [out, ↓reduceIte]
    split <;> (try dsimp only) <;> omega
  simp only [unrank, rout, rn, ↓reduceIte]
  by_cases side : a ≤ m
  · have hh := clipped_left (m-1) (limit-m) (h-m) (m-a) (by omega) (by omega)
    dsimp only at hh
    simp only [rank,out,side,↓reduceIte,Nat.add_sub_cancel,hh.1,hh.2]
    split <;> omega
  · have hh := clipped_right (m-1) (limit-m) (h-m) (a-m) (by omega) (by omega)
    dsimp only at hh
    simp only [rank,out,side,↓reduceIte,Nat.add_sub_cancel,hh.1,hh.2]
    split <;> omega

/-- The two entries that exchange their order at a cross-arm boundary. -/
private theorem left_first {L R s d t : Nat} (dpos : 0 < d) (_tpos : 0 < t)
    (leftLegal : d ≤ L) (rightLegal : t ≤ R) :
    let ls := d + min R (rightBelow s (d-1))
    let rs := t + min L (rightEnergy s t)
    (ls < rs ↔ d ≤ rightEnergy s t) ∧ (rs < ls ↔ rightEnergy s t < d) := by
  have boundary := right_count (s := s) (t := t) (d := d-1)
  dsimp only
  omega

theorem ordered {limit m h a b : Nat} (lo : 0 < m) (mid : m ≤ h) (hi : h ≤ limit)
    (apos : 0 < a) (alegal : a ≤ limit) (bpos : 0 < b) (blegal : b ≤ limit) :
    rank limit m h a < rank limit m h b ↔
      energy m h a < energy m h b ∨ (energy m h a = energy m h b ∧ a < b) := by
  rw [arm_energy mid, arm_energy (a := b) mid]
  have ain : ¬ (a = 0 ∨ limit < a) := by omega
  have bin : ¬ (b = 0 ∨ limit < b) := by omega
  simp only [rank,ain,bin,↓reduceIte]
  by_cases al : a ≤ m <;> by_cases bl : b ≤ m
  · simp only [al,bl,↓reduceIte,rightBelow]
    omega
  · simp only [al,bl,↓reduceIte]
    by_cases am : a = m
    · subst a
      simp [rightBelow,rightEnergy]
      omega
    · have cut := left_first (s := h-m) (d := m-a) (t := b-m) (L := m-1) (R := limit-m)
          (by omega) (by omega) (by omega) (by omega)
      dsimp only at cut
      omega
  · simp only [al,bl,↓reduceIte]
    by_cases bm : b = m
    · subst b
      simp [rightBelow,rightEnergy]
      omega
    · have cut := left_first (s := h-m) (d := m-b) (t := a-m) (L := m-1) (R := limit-m)
          (by omega) (by omega) (by omega) (by omega)
      dsimp only at cut
      omega
  · simp only [al,bl,↓reduceIte,rightEnergy]
    omega

def encode (limit l u : Nat) :=
  rank limit (min (clamp limit l) (clamp limit u)) (max (clamp limit l) (clamp limit u))

def decode (limit l u : Nat) :=
  unrank limit (min (clamp limit l) (clamp limit u)) (max (clamp limit l) (clamp limit u))

theorem roundtrip {limit : Nat} (pos : 0 < limit) (l u a : Nat) :
    decode limit l u (encode limit l u a) = a := by
  apply decode_encode <;> unfold clamp <;> omega

theorem encode_decode {limit : Nat} (pos : 0 < limit) (l u r : Nat) :
    encode limit l u (decode limit l u r) = r := by
  by_cases out : r = 0 ∨ limit < r
  · simp [encode,decode,rank,unrank,out]
  let domain := List.range (limit+1)
  let image := domain.map (encode limit l u)
  have imgSub : image ⊆ domain := by
    intro v hv
    obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hv
    have legal := List.mem_range.mp ha
    apply List.mem_range.mpr
    by_cases zero : a = 0
    · simp [zero,encode,rank]
    · apply Nat.lt_succ_of_le
      apply (rank_bounds _ _ _ (by omega : 0 < a) (by omega : a ≤ limit)).2 <;> unfold clamp <;> omega
  have unique : image.Nodup := by
    apply List.Pairwise.map _ _ List.nodup_range
    intro a b diff eq
    exact diff (by simpa only [roundtrip pos] using congrArg (decode limit l u) eq)
  have found : r ∈ image := by
    apply Classical.byContradiction
    intro missing
    have distinct := List.nodup_cons.mpr ⟨missing,unique⟩
    have sub : r :: image ⊆ domain := by
      intro x hx
      rcases List.mem_cons.mp hx with eq | h
      · subst x; exact List.mem_range.mpr (by omega)
      · exact imgSub h
    have impossible := distinct.length_le_of_subset sub
    simp [image,domain] at impossible
    omega
  obtain ⟨a,_,rfl⟩ := List.mem_map.mp found
  rw [roundtrip pos]

/-- A pairwise exchange certificate for an amplitude histogram and integer code
    prices. Costs and weights are inputs and may be checked on real syntax. -/
theorem exchange (wHigh wLow cheap costly : Nat) (freq : wLow ≤ wHigh) (price : cheap ≤ costly) :
    wHigh*cheap+wLow*costly ≤ wHigh*costly+wLow*cheap := by
  obtain ⟨dw,rfl⟩ := Nat.exists_eq_add_of_le freq
  simp only [Nat.add_mul]
  have := Nat.mul_le_mul_left dw price
  omega

/-- Each step supplies the two signed, reconstructed neighbours and the actual
    regular/bypass choice for this syntax position. Both sides commit the original
    signed level; the next step can read any position already in the history. -/
structure Step where
  regular : Bool
  left : List Int → Int
  above : List Int → Int

def recode (map : Nat → Nat) : Int → Int
  | .ofNat a => .ofNat (map a)
  | .negSucc n => -(map (n+1) : Int)

private theorem recode_negative (f : Nat → Nat) {a : Nat} (pos : 0 < a) :
    recode f (-(a : Int)) = -(f a : Int) := by
  cases a with
  | zero => omega
  | succ n => rfl

def walk (limit : Nat) (inverse : Bool) (state : List Int) :
    List (Step × Int) → List (Step × Int) × List Int
  | [] => ([],state)
  | (p,x)::xs =>
    let l := (p.left state).natAbs
    let u := (p.above state).natAbs
    let f := if inverse then decode limit l u else encode limit l u
    let y := if p.regular then recode f x else x
    let tail := walk limit inverse ((if inverse then y else x)::state) xs
    ((p,y)::tail.1,tail.2)

theorem signed_roundtrip {limit : Nat} (pos : 0 < limit) (l u : Nat) (x : Int) :
    recode (decode limit l u) (recode (encode limit l u) x) = x := by
  have nonZero (a : Nat) (h : 0 < a) : 0 < encode limit l u a := by
    by_cases hi : a ≤ limit
    · apply (rank_bounds _ _ _ h hi).1 <;> unfold clamp <;> omega
    · simp [encode,rank,show limit < a by omega,h]
  cases x with
  | ofNat a => change Int.ofNat (decode limit l u (encode limit l u a)) = _; rw [roundtrip pos]
  | negSucc n =>
    change recode _ (-(encode limit l u (n+1) : Int)) = Int.negSucc n
    rw [recode_negative _ (nonZero _ (by omega)),roundtrip pos]
    rfl

theorem scan_roundtrip {limit : Nat} (pos : 0 < limit) (s : List Int) (xs : List (Step × Int)) :
    walk limit true s (walk limit false s xs).1 = (xs,(walk limit false s xs).2) := by
  induction xs generalizing s with
  | nil => rfl
  | cons entry xs ih =>
    obtain ⟨p,x⟩ := entry
    cases enabled : p.regular <;> simp [walk,enabled,signed_roundtrip pos,ih]

theorem rank_one (limit h a : Nat) : rank limit 1 h a = a := by
  unfold rank
  split <;> (try split) <;> simp [rightBelow] <;> omega

theorem sparse_identity {limit : Nat} (pos : 0 < limit) (l u a : Nat) (sparse : min l u ≤ 1) :
    encode limit l u a = a ∧ decode limit l u a = a := by
  have mode : min (clamp limit l) (clamp limit u) = 1 := by unfold clamp; omega
  have f : encode limit l u a = a := by simp [encode,mode,rank_one]
  exact ⟨f,by simpa only [f] using roundtrip pos l u a⟩

theorem ordered_inputs {limit l u a b : Nat} (apos : 0 < a) (alegal : a ≤ limit)
    (bpos : 0 < b) (blegal : b ≤ limit) :
    encode limit l u a < encode limit l u b ↔
      energy l u a < energy l u b ∨ (energy l u a = energy l u b ∧ a < b) := by
  have e (x : Nat) (hx : 0 < x) (legal : x ≤ limit) :
      energy l u x = energy (min (clamp limit l) (clamp limit u)) (max (clamp limit l) (clamp limit u)) x
        + gap l (clamp limit l) + gap u (clamp limit u) := by
    unfold energy
    rw [clamp_gap hx legal l,clamp_gap hx legal u]
    by_cases h : clamp limit l ≤ clamp limit u
    · simp [Nat.min_eq_left h,Nat.max_eq_right h]; omega
    · have hh : clamp limit u ≤ clamp limit l := by omega
      simp [Nat.min_eq_right hh,Nat.max_eq_left hh]; omega
  unfold encode
  rw [ordered (by unfold clamp; omega) (by omega) (by unfold clamp; omega) apos alegal bpos blegal,
      e a apos alegal,e b bpos blegal]
  omega

end TSPred.IntervalRank
