module
public import TSPred.Remap

@[expose] public section
namespace TSPred.R16

inductive Rule where | median | axial deriving DecidableEq, Repr

/-- Magnitudes of left, above, upper left, two left and two above. Missing slots read zero. -/
structure Hood where
  l : Nat
  u : Nat
  d : Nat
  ll : Nat
  uu : Nat
  deriving Repr

def hoodAt (get : Nat → Nat) (w x y : Nat) : Hood :=
  let i := y*w + x
  ⟨if x > 0 then get (i-1) else 0, if y > 0 then get (i-w) else 0,
   if x > 0 ∧ y > 0 then get (i-w-1) else 0,
   if x ≥ 2 then get (i-2) else 0, if y ≥ 2 then get (i-2*w) else 0⟩

def predict (r : Rule) (h : Hood) : Nat :=
  let p := min (max h.l h.u) (max (min h.l h.u) h.d)
  match r with
  | .median => p
  | .axial => max p (max (min h.l h.ll) (min h.u h.uu))

/-- A proposed amplitude floor must have this spatial evidence. -/
def supported (r : Rule) (h : Hood) (k : Nat) : Prop :=
  (k ≤ h.l ∧ k ≤ h.u) ∨ ((k ≤ h.l ∨ k ≤ h.u) ∧ k ≤ h.d) ∨
  (r = .axial ∧ ((k ≤ h.l ∧ k ≤ h.ll) ∨ (k ≤ h.u ∧ k ≤ h.uu)))

theorem support_iff (r : Rule) (h : Hood) (k : Nat) :
    k ≤ predict r h ↔ supported r h k := by
  have max_iff (a b : Nat) : k ≤ max a b ↔ k ≤ a ∨ k ≤ b := by omega
  have min_iff (a b : Nat) : k ≤ min a b ↔ k ≤ a ∧ k ≤ b := by omega
  cases r <;> simp [predict, supported, max_iff, min_iff] <;> grind

theorem greatest_supported (r : Rule) (h : Hood) :
    supported r h (predict r h) ∧ ∀ k, supported r h k → k ≤ predict r h :=
  ⟨(support_iff ..).mp (Nat.le_refl _), fun _ => (support_iff ..).mpr⟩

theorem upper_bound (r : Rule) (h : Hood) : predict r h ≤ max h.l h.u := by
  cases r <;> simp [predict] <;> omega

def absDiff (a b : Nat) := (a-b) + (b-a)
def localL1 (h : Hood) (p : Nat) := absDiff p h.l + absDiff p h.u + absDiff p h.d

/-- The median minimizes the actual three-sample L1 loss. Moving its output incurs
    at least the distance moved. This objective has no CABAC or source-distortion term. -/
theorem median_l1 (h : Hood) (p : Nat) :
    localL1 h (predict .median h) + absDiff p (predict .median h) ≤ localL1 h p := by
  dsimp only [localL1, absDiff, predict]
  omega

/-- The caller resolves the same TU eligibility flag in the three codec paths.
    An inactive TU uses Current. Path cutoffs are 10, 2 or 0. -/
def effective (r : Rule) (active : Bool) (h : Hood) : Nat :=
  if active then predict r h else max h.l h.u

structure Action where
  p : Nat
  protectOne : Bool
  deriving Repr

def choose (r : Rule) (rank2 active : Bool) (h : Hood) : Action :=
  let p := effective r active h
  let upper := max h.l h.u
  if active && rank2 && p ≤ 1 && upper > 2 then ⟨upper, true⟩ else ⟨p, false⟩

inductive Profile where
  | median | axial | rank2 | syntaxOnly | quantOnly | lumaOnly | chromaOnly | interOnly | intraOnly
  | ibcOnly | nonIbcOnly | pps32
  deriving DecidableEq, Repr

inductive CuKind where
  | inter | intra | ibc | palette
  deriving DecidableEq, Repr

/-- Target TU flag is transform skip, TS residual syntax enabled, BDPCM off.
    The two ablations independently select the quantizer or syntax role. -/
def profileAction (profile : Profile) (quantTrial target : Bool) (h : Hood) (luma : Bool := true)
    (cu : CuKind := .intra) (ppsInitMinus26 : Int := 0) : Action :=
  let roleEnabled := if quantTrial then profile != .syntaxOnly else profile != .quantOnly
  let componentEnabled := (profile != .lumaOnly || luma) && (profile != .chromaOnly || !luma)
  let cuEnabled := (profile != .interOnly || cu == .inter) && (profile != .intraOnly || cu == .intra) &&
    (profile != .ibcOnly || cu == .ibc) && (profile != .nonIbcOnly || cu != .ibc)
  let ppsEnabled := profile != .pps32 || decide (32 ≤ ppsInitMinus26 + 26)
  choose (if profile = .axial then .axial else .median) (profile == .rank2)
    (target && roleEnabled && componentEnabled && cuEnabled && ppsEnabled) h

theorem syntax_only_roles (h : Hood) (target : Bool) :
    profileAction .syntaxOnly true target h = ⟨max h.l h.u, false⟩ ∧
    profileAction .syntaxOnly false target h = profileAction .median false target h := by
  simp [profileAction, choose, effective]

theorem quant_only_roles (h : Hood) (target : Bool) :
    profileAction .quantOnly false target h = ⟨max h.l h.u, false⟩ ∧
    profileAction .quantOnly true target h = profileAction .median true target h := by
  simp [profileAction, choose, effective]

theorem component_roles (trial target luma : Bool) (h : Hood) :
    profileAction (if luma then .lumaOnly else .chromaOnly) trial target h luma =
      profileAction .median trial target h luma ∧
    profileAction (if luma then .chromaOnly else .lumaOnly) trial target h luma =
      ⟨max h.l h.u, false⟩ := by
  cases luma <;> cases trial <;> simp [profileAction, choose, effective]

theorem cu_roles (trial target luma : Bool) (h : Hood) (cu : CuKind) :
    profileAction .interOnly trial target h luma cu =
      (if cu = .inter then profileAction .median trial target h luma cu else ⟨max h.l h.u, false⟩) ∧
    profileAction .intraOnly trial target h luma cu =
      (if cu = .intra then profileAction .median trial target h luma cu else ⟨max h.l h.u, false⟩) := by
  cases cu <;> cases trial <;> simp [profileAction, choose, effective]

/-- The selected member has the full median action and the other has the
    reference action, for either role. The two actions can have the same value. -/
theorem ibc_partition (trial target luma : Bool) (h : Hood) (cu : CuKind) :
    profileAction (if cu = .ibc then .ibcOnly else .nonIbcOnly) trial target h luma cu =
      profileAction .median trial target h luma cu ∧
    profileAction (if cu = .ibc then .nonIbcOnly else .ibcOnly) trial target h luma cu =
      ⟨max h.l h.u, false⟩ := by
  cases cu <;> cases trial <;> simp [profileAction, choose, effective]

/-- Both roles use the signed field from the active picture parameter set. The
    integer threshold in the implementation and the PPS initial-QP test coincide. -/
theorem pps32_roles (trial target luma : Bool) (h : Hood) (cu : CuKind) (delta : Int) :
    profileAction .pps32 trial target h luma cu delta =
      (if 6 ≤ delta then profileAction .median trial target h luma cu
       else ⟨max h.l h.u, false⟩) := by
  have bound : 32 ≤ delta + 26 ↔ 6 ≤ delta := by omega
  by_cases enabled : 6 ≤ delta <;> cases trial <;>
    simp [profileAction, choose, effective, bound, enabled]

theorem choose_bound (r : Rule) (rank2 active : Bool) (h : Hood) :
    (choose r rank2 active h).p ≤ max h.l h.u := by
  have hp : effective r active h ≤ max h.l h.u := by
    cases active <;> simp [effective, upper_bound]
  dsimp only [choose]
  split <;> simp_all

def mapRank (act : Action) (a : Nat) : Nat :=
  if !act.protectOne then encodeLevel act.p a
  else if act.p ≤ 2 ∨ a ≤ 1 then a
  else if a = act.p then 2
  else if a < act.p then a+1 else a

def unmapRank (act : Action) (m : Nat) : Nat :=
  if !act.protectOne then decodeLevel act.p m
  else if act.p ≤ 2 ∨ m ≤ 1 then m
  else if m = 2 then act.p
  else if m ≤ act.p then m-1 else m

theorem rank2_slots (p : Nat) (hp : 2 < p) :
    mapRank ⟨p,true⟩ 1 = 1 ∧ mapRank ⟨p,true⟩ p = 2 := by
  simp [mapRank]; omega

theorem unmap_map (act : Action) (a : Nat) : unmapRank act (mapRank act a) = a := by
  rcases act with ⟨p,b⟩
  cases b <;> simp [unmapRank, mapRank, decode_encode] <;> grind

theorem map_unmap (act : Action) (m : Nat) : mapRank act (unmapRank act m) = m := by
  rcases act with ⟨p,b⟩
  cases b <;> simp [unmapRank, mapRank, encode_decode] <;> grind

def forward (act : Action) (a cutoff : Nat) (bdpcm : Bool) : Nat :=
  if cutoff = 0 ∨ bdpcm = true then a else mapRank act a

def inverse (act : Action) (m cutoff : Nat) (bdpcm : Bool) : Nat :=
  if cutoff = 0 ∨ bdpcm = true then m else unmapRank act m

theorem inverse_forward (act : Action) (a c : Nat) (b : Bool) :
    inverse act (forward act a c b) c b = a := by
  by_cases h : c = 0 ∨ b = true <;> simp [inverse, forward, h, unmap_map]

theorem forward_inverse (act : Action) (m c : Nat) (b : Bool) :
    forward act (inverse act m c b) c b = m := by
  by_cases h : c = 0 ∨ b = true <;> simp [inverse, forward, h, map_unmap]

theorem legal_symbol (act : Action) (a limit c : Nat) (b : Bool) (hp : act.p ≤ limit) (ha : a ≤ limit) :
    forward act a c b ≤ limit := by
  rcases act with ⟨p,b'⟩
  cases b' <;> simp [forward,mapRank,encodeLevel] at * <;> grind

theorem zero_iff (act : Action) (a c : Nat) (b : Bool) : forward act a c b = 0 ↔ a = 0 := by
  rcases act with ⟨p,b'⟩
  cases b' <;> simp [forward,mapRank,encodeLevel] <;> grind

/-- Amount accumulated by Reader passes 1 and 2, and optional Rice payload in pass 3.
    Pure bypass codes the magnitude itself. Regular paths retain parity in the prefix. -/
def splitMagnitude (m cutoff : Nat) : Nat × Option Nat :=
  if cutoff = 0 then (0, some m)
  else if m < cutoff then (m, none)
  else (cutoff + (m-cutoff)%2, some ((m-cutoff)/2))

def joinMagnitude (parts : Nat × Option Nat) (cutoff : Nat) : Nat :=
  parts.1 + (if cutoff = 0 then 1 else 2) * parts.2.getD 0

theorem join_split (m c : Nat) : joinMagnitude (splitMagnitude m c) c = m := by
  by_cases h : c = 0
  · simp [splitMagnitude, joinMagnitude, h]
  · by_cases h' : m < c
    · simp [splitMagnitude, joinMagnitude, h, h']
    · simp [splitMagnitude, joinMagnitude, h, h']
      omega

/-- Number of coefficients in one native TS group for power-of-two dimensions
    up to 32, including the 2-by-4 and 4-by-2 entries of g_log2TxSubblockSize. -/
def groupSize (w h : Nat) : Nat :=
  if min w h = 1 then min 16 (max w h)
  else if min w h = 2 ∧ max w h ≤ 4 then 4 else 16

/-- Shape entries of the native power-of-two ROM for the measured 2..32 domain. -/
def groupAxes (w h : Nat) : Nat × Nat :=
  if w = 1 then (1,min h 16) else if h = 1 then (min w 16,1)
  else if w = 2 then (2,if h ≤ 4 then 2 else 8)
  else if h = 2 then (if w ≤ 4 then 2 else 8,2) else (4,4)

/-- Native diagonal order: group diagonal, group x, within-group diagonal, local x. -/
abbrev scanBefore (gw gh x y X Y : Nat) : Prop :=
  x/gw+y/gh < X/gw+Y/gh ∨
    (x/gw+y/gh = X/gw+Y/gh ∧ (x/gw < X/gw ∨
      (x/gw = X/gw ∧ (x%gw+y%gh < X%gw+Y%gh ∨
        (x%gw+y%gh = X%gw+Y%gh ∧ x%gw < X%gw)))))

theorem spatial_precedes (gw gh x y X Y : Nat) (hx : x ≤ X) (hy : y ≤ Y) (strict : x < X ∨ y < Y) :
    scanBefore gw gh x y X Y := by
  have qx : x/gw ≤ X/gw := Nat.div_le_div_right hx
  have qy : y/gh ≤ Y/gh := Nat.div_le_div_right hy
  unfold scanBefore
  by_cases ex : x/gw = X/gw
  · by_cases ey : y/gh = Y/gh
    · have ax := Nat.mod_add_div x gw
      have bx := Nat.mod_add_div X gw
      have ay := Nat.mod_add_div y gh
      have by' := Nat.mod_add_div Y gh
      rw [ex] at ax
      rw [ey] at ay
      omega
    · omega
  · omega

/-- Applies to offsets (1,0), (0,1), (1,1), (2,0), (0,2), including cross-group reads. -/
theorem offset_precedes (gw gh x y dx dy : Nat) (hx : dx ≤ x) (hy : dy ≤ y) (prior : 0 < dx+dy) :
    scanBefore gw gh (x-dx) (y-dy) x y := by
  apply spatial_precedes <;> omega

def initialBudget (w h : Nat) := (w * h * 7) / 4

def passOneBins (m : Nat) (last seen : Bool) :=
  (if seen || !last then 1 else 0) + (if m = 0 then 0 else 2 + (if m > 1 then 1 else 0))

theorem pass_one_fits (m b : Nat) (last seen : Bool) (h : 4 ≤ b) :
    passOneBins m last seen ≤ b := by
  unfold passOneBins
  split <;> split <;> (try split) <;> omega

/-- Number of visited sites and residual regular-bin budget after each native pass.
    The coefficient-group flag itself does not debit remRegBins. -/
def passOne : List Nat → Nat → Bool → Nat × Nat
  | [], b, _ => (0,b)
  | m :: tail, b, seen =>
    if b < 4 then (0,b) else
      let after := b - passOneBins m tail.isEmpty seen
      let (n, left) := passOne tail after (seen || m != 0)
      (n+1,left)

def passTwo : List Nat → Nat → Nat × Nat
  | [], b => (0,b)
  | m :: tail, b =>
    if b < 4 then (0,b) else
      let (n, left) := passTwo tail (b - min 4 (m/2))
      (n+1,left)

theorem pass_one_budget (ms : List Nat) (b : Nat) (seen : Bool) : (passOne ms b seen).2 ≤ b := by
  induction ms generalizing b seen with
  | nil => simp [passOne]
  | cons m tail ih =>
    simp only [passOne]
    split
    · simp
    · exact Nat.le_trans (ih ..) (Nat.sub_le ..)

theorem pass_two_budget (ms : List Nat) (b : Nat) : (passTwo ms b).2 ≤ b := by
  induction ms generalizing b with
  | nil => simp [passTwo]
  | cons m tail ih =>
    simp only [passTwo]
    split
    · simp
    · exact Nat.le_trans (ih ..) (Nat.sub_le ..)

/-- -1 designates a nonsignificant group; other entries are the three native cutoffs. -/
def groupPlan (mapped : List Nat) (b : Nat) : List Int × Nat :=
  if mapped.all (· == 0) then (List.replicate mapped.length (-1), b) else
    let (p1, b1) := passOne mapped b false
    let (p2, b2) := passTwo mapped b1
    ((List.range mapped.length).map (fun i => if i < p2 then 10 else if i < p1 then 2 else 0), b2)

theorem group_budget (mapped : List Nat) (b : Nat) : (groupPlan mapped b).2 ≤ b := by
  dsimp only [groupPlan]
  split
  · exact Nat.le_refl _
  · exact Nat.le_trans (pass_two_budget ..) (pass_one_budget ..)

structure Site where
  x : Nat
  y : Nat
  cutoff : Nat

abbrev State := Nat → Nat

def put (s : State) (idx a : Nat) : State := fun k => if k = idx then a else s k

def stepAction (r : Rule) (rank2 active : Bool) (w : Nat) (s : State) (t : Site) : Action :=
  choose r rank2 active (hoodAt s w t.x t.y)

def emit (r : Rule) (rank2 active bdpcm : Bool) (w : Nat) (s : State) (t : Site) (a : Nat) :=
  (splitMagnitude (forward (stepAction r rank2 active w s t) a t.cutoff bdpcm) t.cutoff,
   put s (t.y*w+t.x) a)

def receive (r : Rule) (rank2 active bdpcm : Bool) (w : Nat) (s : State) (t : Site)
    (parts : Nat × Option Nat) :=
  let a := inverse (stepAction r rank2 active w s t) (joinMagnitude parts t.cutoff) t.cutoff bdpcm
  (a, put s (t.y*w+t.x) a)

theorem synchronized_step (r : Rule) (rank2 active bdpcm : Bool) (w : Nat) (s : State) (t : Site) (a : Nat) :
    receive r rank2 active bdpcm w s t (emit r rank2 active bdpcm w s t a).1 =
    (a, (emit r rank2 active bdpcm w s t a).2) := by
  simp [receive, emit, join_split, inverse_forward]

abbrev Parts := Nat × Option Nat

def writeScan (r : Rule) (rank2 active bd : Bool) (w : Nat) (s : State) :
    List (Site × Nat) → List (Site × Parts)
  | [] => []
  | (t,a)::rest =>
    let (bits, next) := emit r rank2 active bd w s t a
    (t,bits)::writeScan r rank2 active bd w next rest

def readScan (r : Rule) (rank2 active bd : Bool) (w : Nat) (s : State) :
    List (Site × Parts) → List (Site × Nat)
  | [] => []
  | (t,bits)::rest =>
    let (a, next) := receive r rank2 active bd w s t bits
    (t,a)::readScan r rank2 active bd w next rest

theorem scan_roundtrip (r : Rule) (rank2 active bd : Bool) (w : Nat) (s : State)
    (items : List (Site × Nat)) :
    readScan r rank2 active bd w s (writeScan r rank2 active bd w s items) = items := by
  induction items generalizing s with
  | nil => rfl
  | cons item rest ih =>
    rcases item with ⟨t,a⟩
    simp [writeScan, readScan, emit, receive, join_split, inverse_forward, ih]

/-- The input sign is the regular sign flag or the bypass sign bit. -/
def withSign (negative : Bool) (a : Nat) : Int :=
  if negative then -(a : Int) else (a : Int)

theorem signed_reconstruction (act : Action) (q : Int) (cutoff : Nat) (b : Bool) :
    withSign (decide (q < 0))
      (inverse act (joinMagnitude (splitMagnitude (forward act q.natAbs cutoff b) cutoff) cutoff) cutoff b) = q := by
  rw [join_split, inverse_forward]
  cases q <;> simp [withSign] <;> omega

/-- Native RDOQ integer candidate construction on a target TU. qBits ≥ 1, src is the
    unsigned magnitude, qScale is g_quantScales, the native Intermediate_Int is signed 32-bit.
    The subsequent floating D+lambda*R comparison and CG clearing are performed by the codec. -/
def quantCandidates (src qScale qBits range : Nat) (act : Action) : List Nat :=
  let half := 2^(qBits-1)
  let step := 2^qBits
  let maxQ := 2^range-1
  let v := min (src*qScale) (2^31-1-half)
  let round := min maxQ ((v+half)/step)
  let low := max 1 (round-1)
  let up := min maxQ (min maxQ (v/step) + 1)
  let allowUp := if act.protectOne then decide (up = act.p ∧ act.p > 2) else decide (encodeLevel act.p up = 1)
  [round] ++ (if low ≠ round then [low] else []) ++
    (if up ≠ round ∧ up ≠ low ∧ allowUp then [up] else [])

private theorem trials_nodup (r l u : Nat) (allow : Bool) :
    ([r] ++ (if l ≠ r then [l] else []) ++
      (if u ≠ r ∧ u ≠ l ∧ allow then [u] else [])).Nodup := by
  by_cases hl : l = r <;> by_cases hu : u = r <;> by_cases hul : u = l <;>
    cases allow <;> simp_all [eq_comm]

theorem quant_candidates_nodup (src qScale qBits range : Nat) (act : Action) :
    (quantCandidates src qScale qBits range act).Nodup := by
  unfold quantCandidates
  apply trials_nodup

private theorem trials_bounded (r l u limit : Nat) (allow : Bool)
    (hr : r ≤ limit) (hl : l ≤ limit) (hu : u ≤ limit) :
    ∀ a ∈ ([r] ++ (if l ≠ r then [l] else []) ++
      (if u ≠ r ∧ u ≠ l ∧ allow then [u] else [])), a ≤ limit := by
  intro a ha
  by_cases h : l = r <;> by_cases k : u ≠ r ∧ u ≠ l ∧ allow <;>
    simp_all <;> grind

theorem quant_candidates_legal (src qScale qBits range : Nat) (act : Action) (hr : 0 < range) :
    ∀ a ∈ quantCandidates src qScale qBits range act, a ≤ 2^range-1 := by
  have hb : 1 ≤ 2^range-1 := by
    obtain ⟨n,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (by omega : range ≠ 0)
    have hn : 0 < (2:Nat)^n := Nat.two_pow_pos n
    rw [Nat.pow_succ]
    omega
  unfold quantCandidates
  apply trials_bounded
  · apply Nat.min_le_left
  · exact Nat.max_le.mpr ⟨hb, Nat.le_trans (Nat.sub_le ..) (Nat.min_le_left ..)⟩
  · apply Nat.min_le_left

/-- Encoder-only extension. The shift bound protects the native signed distortion
    expression. For a non-last rounded zero its scorer returns immediately. -/
def extraCandidates (base : List Nat) (p range qBits budget : Nat) (last target : Bool) : List Nat :=
  if target ∧ budget ≥ 4 ∧ p > 1 ∧ p ∉ base ∧ (base.headD 0 ≠ 0 ∨ last) ∧
      p ≤ 2^range-1 ∧ p ≤ (2^31-1)/2^qBits then base ++ [p] else base

theorem extra_preserves (base : List Nat) (p range bits budget : Nat) (last target : Bool) :
    ∀ a ∈ base, a ∈ extraCandidates base p range bits budget last target := by
  intro a ha
  unfold extraCandidates
  split <;> simp_all

theorem extra_nodup (base : List Nat) (p range bits budget : Nat) (last target : Bool) (h : base.Nodup) :
    (extraCandidates base p range bits budget last target).Nodup := by
  have append_one (xs : List Nat) (hx : xs.Nodup) (hp : p ∉ xs) : (xs ++ [p]).Nodup := by
    induction xs with
    | nil => simp
    | cons a xs ih => simp_all [List.nodup_cons, List.mem_append, eq_comm]
  unfold extraCandidates
  split
  · apply append_one _ h
    grind
  · exact h

theorem extra_new_legal (base : List Nat) (p range bits budget a : Nat) (last target : Bool)
    (h : a ∈ extraCandidates base p range bits budget last target) (newLevel : a ∉ base) :
    a = p ∧ a ≤ 2^range-1 ∧ a ≤ (2^31-1)/2^bits := by
  unfold extraCandidates at h
  split at h <;> simp_all

/-- Binary64 values are copied by bit pattern. Keep the rate-state and winner of
    the selected native trial together. cost is the actual floating-point D+λR. -/
structure Trial where
  level : Nat
  costBits : UInt64
  sigBits : UInt64
  bins : Nat
  deriving DecidableEq, Repr

def chooseTrial (old extra : Trial) : Trial :=
  if Float.ofBits extra.costBits < Float.ofBits old.costBits then extra else old

theorem change_requires_strict (old extra : Trial) (changed : chooseTrial old extra ≠ old) :
    Float.ofBits extra.costBits < Float.ofBits old.costBits ∧ chooseTrial old extra = extra := by
  unfold chooseTrial at *
  split at changed <;> simp_all

end TSPred.R16
