module
public import TSPred.AmplitudeCentroid

/-! Sparse, explicitly decodable common-mode offsets. Gaps are measured in the
    canonical raster order of eligible transform leaves of one colour plane.
    All costs below include the "more" bit and the sign/magnitude code. -/
@[expose] public section
namespace TSPred.SparseDC
open TSPred.AmplitudeCentroid

def unsignedBits (v : Nat) := 1+2*(v+1).log2
def amplitudeBits (mag : Nat) := 1+unsignedBits (mag-1)
def linkBits (distance : Nat) := 1+unsignedBits (distance-1)

theorem band_constant {i j : Nat} (pi : i>0) (pj : j>0) (same : i.log2=j.log2) :
    linkBits i=linkBits j ∧ amplitudeBits i=amplitudeBits j := by
  simp [linkBits,amplitudeBits,unsignedBits,show i-1+1=i by omega,show j-1+1=j by omega,same]

def headroom (lo hi x s : Int) := if s=1 then hi-x else x-lo

theorem one_step (o x d : Int) :
    square (x+d+1-o)-square (x+d-o) = 2*d+1-2*(o-x) := by
  unfold square; grind

theorem clipped_increment (o x lo hi sign m : Int) (inside : lo≤x ∧ x≤hi) (pos : 0<m)
    (sgn : sign=1 ∨ sign= -1) :
    let dm:=corrected lo hi x sign m
    let prev:=corrected lo hi x sign (m-1)
    delta o prev dm =
      if m≤headroom lo hi x sign then (2*m-1)-2*sign*(o-x) else 0 := by
  by_cases h : m ≤ headroom lo hi x sign
  · have a : corrected lo hi x sign m = x+sign*m := by
      rcases sgn with z|z <;> subst sign <;> simp [corrected,clamp,headroom] at * <;> omega
    have b : corrected lo hi x sign (m-1) = x+sign*(m-1) := by
      rcases sgn with z|z <;> subst sign <;> simp [corrected,clamp,headroom] at * <;> omega
    simp only [h,↓reduceIte,a,b,delta,square]
    rcases sgn with z|z <;> subst sign <;> grind
  · have same : corrected lo hi x sign m = corrected lo hi x sign (m-1) := by
      rcases sgn with z|z <;> subst sign <;> simp [corrected,clamp,headroom] at * <;> omega
    simp [h,same,delta]

/-- Outside the largest observed signed error a further signed step cannot
    reduce SSE. Sign/Exp-Golomb length is nondecreasing there. -/
theorem beyond_source (o x lo hi s d : Int) (inside : lo≤x ∧ x≤hi) (sgn : s=1 ∨ s= -1)
    (pos : 0<d) (past : s*(o-x)<d) :
    0 ≤ delta o (corrected lo hi x s (d-1)) (corrected lo hi x s d) := by
  rw [clipped_increment o x lo hi s d inside pos sgn]
  split
  · rcases sgn with eq|eq <;> subst s <;> simp_all <;> omega
  · omega

/-- Predecessor j ranges over the maximal dyadic interval where the actual gap
    code length is constant. The returned witness must be an actual maximum. -/
def bestScore : List Int → Int → Int
  | [], start => start
  | x::xs, start => bestScore xs (max x start)

theorem best_ge (xs : List Int) (start : Int) :
    start ≤ bestScore xs start ∧ ∀ t ∈ xs,t ≤ bestScore xs start := by
  induction xs generalizing start with
  | nil => simp [bestScore]
  | cons h tail ih =>
    have next:=ih (max h start)
    simp only [bestScore,List.mem_cons]
    constructor
    · omega
    · intro t ht
      rcases ht with eq|inside
      · subst t;omega
      · exact next.2 t inside

theorem gap_bin {d : Nat} (p : d>0) : 2^d.log2 ≤ d ∧ d < 2^(d.log2+1) :=
  ⟨Nat.log2_self_le (by omega),Nat.lt_log2_self⟩

/-- Extending any valid prefix ending at j has an additive score independent
    of earlier indices. This induction proves dominance for the full path over
    certified local maxima; the real implementation checks each range maximum. -/
inductive Path where | start | append (old : Path) (index : Nat)

def last : Path → Nat | .start => 0 | .append _ i => i
def legal : Path → Prop
  | .start => True
  | .append p i => legal p ∧ last p<i

def score (reward : Nat → Int) (lambda : Int) : Path → Int
  | .start => 0
  | .append p i => score reward lambda p + reward i - lambda*(linkBits (i-last p) : Nat)

theorem path_upper (reward : Nat → Int) (lambda : Int) (bound : Nat → Int)
    (root : 0≤bound 0)
    (edges : ∀ j i, j<i → bound j+reward i-lambda*(linkBits (i-j) : Nat)≤bound i)
    (p : Path) (valid : legal p) : score reward lambda p ≤ bound (last p) := by
  induction p with
  | start => exact root
  | append p i ih =>
    obtain ⟨v,order⟩:=valid
    have old:=ih v
    have transition:=edges (last p) i order
    change score reward lambda p+_ - _ ≤ bound i
    omega

end TSPred.SparseDC
