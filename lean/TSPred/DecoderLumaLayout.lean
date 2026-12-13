module
public import Std

/- The x86 extended ALF path handles four adjacent pixels at a time. A lane
   is a pair of signed 16-bit coefficients (or clips), copied as 32 bits. -/
@[expose] public section
namespace TSPred.DecoderLumaLayout

abbrev Lane := BitVec 32
structure Quad where
  x : Lane
  y : Lane
  z : Lane
  w : Lane
deriving DecidableEq

def low32 (a b : Quad) : Quad := ⟨a.x,b.x,a.y,b.y⟩
def high32 (a b : Quad) : Quad := ⟨a.z,b.z,a.w,b.w⟩
def low64 (a b : Quad) : Quad := ⟨a.x,a.y,b.x,b.y⟩
def high64 (a b : Quad) : Quad := ⟨a.z,a.w,b.z,b.w⟩

def column (q : Quad) (k : Fin 4) :=
  match k.val with
  | 0 => q.x
  | 1 => q.y
  | 2 => q.z
  | _ => q.w

def broadcast (q : Quad) (k : Fin 4) : Quad :=
  let v := column q k
  ⟨v,v,v,v⟩

/-- Original shuffle_epi32(...,0x88) followed by blend_epi16(...,0xf0). -/
def oldColumn (a b c d : Quad) (k : Fin 4) : Quad :=
  let ab := low64 (broadcast a k) (broadcast b k)
  let cd := low64 (broadcast c k) (broadcast d k)
  ⟨ab.x,ab.z,cd.x,cd.z⟩

def newColumn (a b c d : Quad) (k : Fin 4) : Quad :=
  match k.val with
  | 0 => low64 (low32 a b) (low32 c d)
  | 1 => high64 (low32 a b) (low32 c d)
  | 2 => low64 (high32 a b) (high32 c d)
  | _ => high64 (high32 a b) (high32 c d)

theorem transpose_exact (a b c d : Quad) (k : Fin 4) :
    newColumn a b c d k = oldColumn a b c d k := by
  rcases k with ⟨_|_|_|_|i,h⟩ <;> first | rfl | omega

/-- A classifier consists of a luma class and two low transpose bits. -/
abbrev Key := Fin (25*4)
theorem index (c : Fin 25) (t : Fin 4) :
    4*c.val+t.val < 100 ∧ (4*c.val+t.val)/4=c.val ∧ (4*c.val+t.val)%4=t.val := by omega

/-- The two bytes of sh(i) select the two consecutive bytes of one short.
    Bit 7 chooses one of the two inputs. In the second shuffle the select
    bits are toggled, so exactly one input contributes to each output byte. -/
def selector (i : Nat) := 0x0202 * (i % 8) + 0x0100 + 0x1010 * (i / 8 * 8)

theorem selectors_match : ∀ i : Fin 16,
    selector i.val % 256 = 2 * (i.val % 8) + 128 * (i.val / 8) ∧
    selector i.val / 256 = 2 * (i.val % 8) + 1 + 128 * (i.val / 8) := by decide

/-- A separate cache is constructed for each invocation of the filter. Its
    source contains the already-permuted vectors and the scale for that call. -/
structure Entry where
  vectors : Fin 2 → Fin 5 → Quad
  scale : Int

abbrev Cache := Key → Option Entry
def fresh : Cache := fun _ => none
def valid (source : Key → Entry) (cache : Cache) :=
  ∀ k v, cache k = some v → v = source k

def access (source : Key → Entry) (cache : Cache) (key : Key) : Entry × Cache :=
  match cache key with
  | some v => (v, cache)
  | none => (source key, fun k => if k = key then some (source key) else cache k)

theorem start (source : Key → Entry) : valid source fresh := by simp [valid,fresh]

theorem lookup (s : Key → Entry) (t : Cache) (k : Key) (h : valid s t) :
    (access s t k).1 = s k ∧ valid s (access s t k).2 := by
  cases hx : t k with
  | some v => simp only [access,hx];exact ⟨h k v hx,h⟩
  | none =>
    simp only [access,hx]
    refine ⟨True.intro, ?_⟩
    intro j v hj
    by_cases eq : j=k
    · subst j;simpa [eq_comm] using hj
    · exact h j v (by simpa [eq] using hj)

def gather (source : Key → Entry) (cache : Cache) : List Key → List Entry
  | [] => []
  | k :: ks =>
    let (params, updated) := access source cache k
    params :: gather source updated ks

/-- The order includes every lane and every row in this filter call. Keys
    can repeat in any order. The source is fixed until the next filter call. -/
theorem gather_exact (s : Key → Entry) (keys : List Key) (t : Cache) (h : valid s t) :
    gather s t keys = keys.map s := by
  induction keys generalizing t with
  | nil => rfl
  | cons k ks ih =>
    obtain ⟨value, next⟩ := lookup s t k h
    simp only [gather, List.map_cons, value, ih _ next]

theorem block_exact (s : Key → Entry) (keys : List Key) :
    gather s fresh keys = keys.map s := gather_exact s keys fresh (start s)

/-- The scale comes from the same class regardless of the transpose bits.
    For both the coefficient vectors and the clipping vectors, a hit or a
    miss gives the identical packed column used by the original multiply. -/
theorem lanes_exact (s : Key → Entry) (a b c d : Key) (kind : Fin 2)
    (group : Fin 5) (col : Fin 4) (t : Cache) (h : valid s t) :
    let v := fun e : Entry => e.vectors kind group
    let (p, t₁) := access s t a
    let (q, t₂) := access s t₁ b
    let (r, t₃) := access s t₂ c
    let (u, _) := access s t₃ d
    (p.scale,q.scale,r.scale,u.scale) = ((s a).scale,(s b).scale,(s c).scale,(s d).scale) ∧
    newColumn (v p) (v q) (v r) (v u) col = oldColumn (v (s a)) (v (s b)) (v (s c)) (v (s d)) col := by
  obtain ⟨ha, h₁⟩ := lookup s t a h
  obtain ⟨hb, h₂⟩ := lookup s _ b h₁
  obtain ⟨hc, h₃⟩ := lookup s _ c h₂
  obtain ⟨hd, _⟩ := lookup s _ d h₃
  simp only [ha,hb,hc,hd,transpose_exact,and_self]

/-- Both kernels consume groups of four pairs. The short kernel takes only
    columns 0 and 1 of vector 4. The cache is never indexed by a sixth vector. -/
theorem tail (n i : Nat) (shape : n=18 ∨ n=20) (inside : i<5) :
    4*i+1<n ∧ (4*i+2<n ↔ 4*i+3<n) ∧ (4*i+2≥n ↔ i=4 ∧ n=18) := by omega

end TSPred.DecoderLumaLayout
