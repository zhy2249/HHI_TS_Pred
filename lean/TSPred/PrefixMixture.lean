module
public import TSPred.StoppedInnovation
public import TSPred.CausalGate
@[expose] public section
namespace TSPred.PrefixMixture
open PrefixInnovation

def mid (a b : Nat) := (a+b+1)/2
def gap (a b : Nat) := max (a-b) (b-a)
def risk (x a b : Nat) := max (gap x a) (gap x b)

/-- With slope drift between two endpoint predictions the centre
    minimizes worst absolute row displacement, including odd spans. -/
theorem robust (a b x : Nat) : risk (mid a b) a b ≤ risk x a b := by
  unfold risk gap mid
  omega

/-- Hold unnormalised masses A,B for the endpoints and C for the
    midpoint. The equal-weight two-level blend starts at (1,1,2).
    Clearing denominators gives the ideal likelihood product. -/
structure Trial where
  left : Nat
  right : Nat
  centre : Nat

def mass (a b c : Nat) : List Trial → Nat
 | [] => a+b+c
 | t::ts => mass (a*t.left) (b*t.right) (c*t.centre) ts

theorem chain (xs : List Trial) (a b c : Nat) :
    mass a b c xs = a*(xs.map Trial.left).prod +
      b*(xs.map Trial.right).prod + c*(xs.map Trial.centre).prod := by
  induction xs generalizing a b c with
  | nil => simp [mass]
  | cons e xs ih => simp [mass,ih,Nat.mul_assoc]

theorem regret (xs : List Trial) :
    max (max (xs.map Trial.left).prod (xs.map Trial.right).prod)
      (2*(xs.map Trial.centre).prod) ≤ mass 1 1 2 xs := by
  rw [chain]
  omega

/-- Practical state is updated only from observed Q15 prices. -/
structure Evidence where
  outer : Int := 0
  inner : Int := 0
  deriving Inhabited

structure Offer where
  base : Nat
  full : Nat
  centre : Nat
  edge : Nat
  row : Nat

def choose (mant : Nat → Nat) (w : Evidence) (s : State) (j : Nat) (k : Int) : Offer :=
  let b:=(target s j k).toNat
  let c:=mid j b
  let t:=CausalGate.forecast mant w.inner j b
  ⟨j,b,c,t,CausalGate.forecast mant w.outer t c⟩

def feedback (price : Nat → Nat) (w : Evidence) (o : Offer) : Evidence :=
  ⟨CausalGate.advance w.outer (price o.edge) (price o.centre),
   CausalGate.advance w.inner (price o.base) (price o.full)⟩

theorem valid (mant : Nat → Nat) (w : Evidence) (s : State) (j : Nat) (k : Int) (h : j<512) :
    (choose mant w s j k).row < 512 := by
  have b : (target s j k).toNat < 512 := by have := legal s j k; omega
  have c : mid j (target s j k).toNat < 512 := by unfold mid; omega
  exact CausalGate.valid _ _ _ _ (CausalGate.valid _ _ _ _ h b) c

theorem unchanged (mant : Nat → Nat) (s : Int) (j : Nat) :
    CausalGate.forecast mant s j j = j := by
  let w:=TemporalEvidence.weight mant s
  have h : w≤CausalGate.W := by
    unfold w TemporalEvidence.weight
    split
    · exact TemporalEvidence.minority_bound _ _
    · exact Nat.sub_le _ _
  have mul : (CausalGate.W-w)*(64*j+32)+w*(64*j+32)=CausalGate.W*(64*j+32) := by
    rw [← Nat.add_mul, Nat.sub_add_cancel h]
  simp only [CausalGate.forecast]
  rw [mul]
  unfold CausalGate.W
  omega

theorem beforeHit (mant : Nat → Nat) (w : Evidence) (s : State) (j : Nat) (k : Int)
    (h : j<512) (prefixZero : s.hits=0) :
    choose mant w s j k = ⟨j,j,j,j,j⟩ := by
  have f := first s j k prefixZero (by omega)
  have m : mid j j=j := by unfold mid; omega
  simp [choose,f,m,unchanged]

end TSPred.PrefixMixture
