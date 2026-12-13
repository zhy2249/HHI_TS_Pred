module
public import TSPred.NearResidual
@[expose] public section
namespace TSPred.TSSelection

/-- Explicit TS flag, after the coefficient-presence test and the
    joint-chroma return. Component ids are Y=0, Cb=1 and Cr=2.
    The slice TS residual disable flag does not suppress this flag. -/
def explicitBin (cbf enabled sbt bdpcm : Bool) (comp joint width height limit : Nat) :=
  cbf && !(comp == 2 && joint == 3) && enabled &&
    decide (width ≤ 2^limit) && decide (height ≤ 2^limit) && !sbt && !bdpcm

def family (comp : Nat) := if comp=0 then 0 else 1
def cell (lw lh : Nat) := lw+lh

theorem orientation (a b : Nat) : cell a b = cell b a := by unfold cell; omega

theorem area (lw lh : Nat) : 2^(cell lw lh) = 2^lw*2^lh := by
  rw [cell,Nat.pow_add]

theorem domain (lw lh : Nat) (w : lw≤5) (h : lh≤5) : cell lw lh<11 := by
  unfold cell
  omega

theorem excluded (flag e s b : Bool) (w h limit : Nat) :
    explicitBin flag e s b 2 3 w h limit=false ∧
    explicitBin flag e s true 0 0 w h limit=false ∧
    explicitBin flag e true b 1 0 w h limit=false := by simp [explicitBin]

/-- At one area scale s is silent mass, q the mass free of coherent
    components (including silence) and d total mass. In the hypothesis
    TS wins only if the event is nonempty and free of coherent energy.
    Two independent equal halves then have masses s², q², d². -/
def ts (s q : Nat) := q-s
def transform (q d : Nat) := d-q

theorem partition (s q d : Nat) (lo : s≤q) (hi : q≤d) :
    ts s q+transform q d = d-s := by unfold ts transform; omega

theorem doubleDifference (a b : Nat) (le : a≤b) :
    b*b-a*a=(b-a)*(b+a) := by
  have sum : b=a+(b-a):=by omega
  have eq : b*b=a*a+(b-a)*(b+a) := by grind
  omega

theorem doubledOdds (s q d : Nat) (lo : s≤q) (hi : q≤d) :
    ts (s*s) (q*q) * transform q d ≤ ts s q * transform (q*q) (d*d) := by
  unfold ts transform
  rw [doubleDifference s q lo,doubleDifference q d hi]
  rw [Nat.mul_right_comm (q-s) (q+s) (d-q),← Nat.mul_assoc]
  exact Nat.mul_le_mul_left _ (show q+s≤d+q by omega)

/-- The nonempty conditioning can reverse the trend under heterogeneity.
    A sparse TS-only population and a dense transform-only population
    of equal prior mass: conditional TS share rises from 1/3 to 3/7. -/
theorem mixingReversal :
    (ts 1 2 + ts 0 0)*(transform 4 4+transform 0 4) <
    (ts 1 4 + ts 0 0)*(transform 2 2+transform 0 2) := by decide

/-- Actual coding model: an ordered odds correction of the original
    probability row. Optimisation is over the stated integer proxy grid,
    independent of the correctness of the three-population hypothesis. -/
theorem againstConstant (d k : Int) (cs : List SuffixPool.Cell)
    (cert : SuffixPool.certificate d 0 d cs=true)
    (lo : 0≤k) (hi : k≤d) :
    SuffixPool.loss d cs (cs.map SuffixPool.Cell.x) ≤
    SuffixPool.loss d cs (List.replicate cs.length k) :=
  NearResidual.againstCommon d k cs cert lo hi

end TSPred.TSSelection
