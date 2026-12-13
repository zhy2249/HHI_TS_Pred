module
public import TSPred.ConditionalSupport
public import TSPred.PrefixInnovation
@[expose] public section
namespace TSPred.ExposureShift
open PrefixInnovation (M objective)

/-- Per picture and legal support stage. x=64 log₂(area), p=2j+1,
    v=p(1024-p), e=1024 y-p. All moment sums are exact offline integers. -/
structure Moments where
  w : Int := 0
  h : Int := 0
  xx : Int := 0
  r : Int := 0
  t : Int := 0
  deriving Inhabited

def observe (a : Moments) (x v e : Int) : Moments :=
  ⟨a.w+v, a.h+x*v, a.xx+x*x*v, a.r+e, a.t+x*e⟩
def cov (a : Moments) := a.w*a.t-a.h*a.r
def norm (a : Moments) := a.w*a.xx-a.h*a.h

/-- Eliminate a group-specific nuisance term e ↦ e+λv exactly. -/
theorem nuisance (a : Moments) (l : Int) :
    cov {a with r:=a.r+l*a.w, t:=a.t+l*a.h} = cov a := by unfold cov; grind

def cross (a : Moments) (x v e : Int) := a.w*x*e - a.h*e - v*x*a.r + v*a.t
def weight (a : Moments) (x v : Int) := v*(a.w*x*x-2*x*a.h+a.xx)

/-- Adding one event contributes precisely its pairwise contrasts with
    the prefix. No division by the energy of a sparsely visited stage. -/
theorem update (a : Moments) (x v e : Int) :
    cov (observe a x v e) = cov a + cross a x v e ∧
    norm (observe a x v e) = norm a + weight a x v := by
  unfold cov norm observe cross weight
  constructor <;> grind

theorem pair (x z v w e f k : Int) :
    let a:=observe {} z w f
    (M*(w*e-v*f) - k*(x-z)*v*w)^2 - (M*(w*e-v*f))^2 =
      v*w*objective (cross a x v e) (weight a x v) k := by
  simp only [objective,cross,weight,observe,Int.zero_add]
  grind

def certificate (u v k : Int) :=
  0≤k ∧ ((k=0 ∧ u≤0 ∧ 0≤v) ∨ PrefixInnovation.certificate u v k)

theorem minimum {u v k : Int} (h : certificate u v k) (z : Int) (p : 0≤z) :
    objective u v k ≤ objective u v z := by
  rcases h.2 with h|h
  · obtain ⟨rfl,a,b⟩:=h
    have pos:=Int.mul_nonneg (Int.mul_nonneg b p) p
    have neg:=Int.mul_nonpos_of_nonpos_of_nonneg
      (Int.mul_nonpos_of_nonneg_of_nonpos (show 0≤2*M by decide) a) p
    unfold objective
    omega
  · exact PrefixInnovation.optimum h z

/-- 0..9 are non-I stages from ConditionalSupport. 10..13 are
    I-slice Y, Cb, Cr after Cb=0 and Cr after Cb=1. -/
def slot (x : RootSupport.Input) : Option Nat :=
  if x.sliceI then
    if RootSupport.eligible {x with sliceI:=false} then
      some (if x.c=0 then 10 else if x.c=1 then 11 else if x.prior then 13 else 12)
    else none
  else if RootSupport.stage x=0 then none
  else some (ConditionalSupport.key (RootSupport.family x) (RootSupport.stage x))

theorem slotBound (x : RootSupport.Input) (k : Nat) (h : slot x=some k) : k<14 := by
  have b:=RootSupport.domain x
  unfold slot ConditionalSupport.key at h
  grind

structure Centroid where
  w : Nat := 0
  h : Nat := 0
  deriving Inhabited

def add (a : Centroid) (x v : Nat) : Centroid :=
  if a.w≥2^49 then ⟨v,x*v⟩ else ⟨a.w+v,a.h+x*v⟩

def state (a : Centroid) := a.w≤2^49+2^18 ∧ a.h≤640*a.w

def signal (a : Centroid) (x : Nat) : Int := (x:Int) - ((a.h+a.w/2)/a.w:Nat)
def variance (j : Nat) := (2*j+1)*(1023-2*j)

theorem boundedVariance (j : Nat) (hj : j<512) :
    0<variance j ∧ variance j≤2^18 := by
  have pos:=Nat.mul_pos (show 0<2*j+1 by omega) (show 0<1023-2*j by omega)
  have z:=SuffixPool.square ((2*j:Int)-511)
  have eq : (2*(j:Int)+1)*(1023-2*j)+ (2*(j:Int)-511)^2 = 262144 := by grind
  unfold variance
  constructor
  · exact pos
  · have m:=Int.ofNat_le.mpr (show 2*j≤1023 by omega)
    rw [← Int.ofNat_le]
    simp only [Int.natCast_mul,Int.natCast_add,Int.natCast_sub (show 2*j≤1023 by omega),
               Int.cast_ofNat_Int,Int.natCast_pow]
    omega

theorem updateBound (a : Centroid) (x v : Nat) (s : state a) (q : x≤640) (h : 0<v ∧ v≤2^18) :
    state (add a x v) ∧ 0<(add a x v).w ∧
    (add a x v).h + (add a x v).w/2 < 2^64 := by
  have bound:=Nat.mul_le_mul_right v q
  unfold state at *
  unfold add
  split <;> simp only <;> omega

theorem centered (a : Centroid) (x : Nat) (s : state a) (p : 0<a.w) (q : x≤640) :
    -640≤signal a x ∧ signal a x≤640 := by
  have small : (a.h+a.w/2)/a.w < 641 := by
    apply (Nat.div_lt_iff_lt_mul p).mpr
    unfold state at s
    omega
  unfold signal
  generalize (a.h+a.w/2)/a.w=z at small ⊢
  omega

theorem first (x v : Nat) (h : 0<v) : signal (add {} x v) x = 0 := by
  simp only [add,show ¬(0:Nat)≥2^49 by decide,↓reduceIte,Nat.zero_add,signal]
  rw [Nat.mul_comm, Nat.mul_add_div h, Nat.div_eq_of_lt (show v/2<v by omega)]
  simp

/-- The fitted slope is in 2^32 units of row numerator per variance.
    A reciprocal odds adjustment has the same first-order response and
    never leaves a zero probability. The 1024 scale gives 2^22. -/
def odds (d : Int) : BracketOdds.Mass := ⟨2^22+d.toNat,2^22+(-d).toNat⟩
def applyShift (j : Nat) (k s : Int) := BracketOdds.tilt (odds (k*s)) j

theorem response (p d : Int) :
    let u: Int:=(odds d).up
    let v: Int:=(odds d).down
    1024*(p*u)-p*(p*u+(1024-p)*v) = p*(1024-p)*d := by
  have eq : ((odds d).up:Int) - (odds d).down = d := by unfold odds; simp; omega
  dsimp only
  conv => rhs; rw [← eq]
  grind

theorem legal (j : Nat) (k s : Int) (hj : j<512) (hk : 0≤k ∧ k≤2^24)
    (hs : -640≤s ∧ s≤640) :
    applyShift j k s < 512 ∧ 512*BracketOdds.yes (odds (k*s)) j < 2^64 ∧
    BracketOdds.total (odds (k*s)) j < 2^64 := by
  have lo:=Int.mul_le_mul_of_nonneg_left hs.1 hk.1
  have hi:=Int.mul_le_mul_of_nonneg_left hs.2 hk.1
  exact ⟨BracketOdds.row_valid _ _ hj (by unfold odds; simp; omega),
    BracketOdds.wide _ _ hj (by unfold odds; simp;omega) (by unfold odds; simp;omega)⟩

theorem neutral (j : Nat) (k : Int) (hj : j<512) : applyShift j k 0 = j := by
  exact BracketOdds.identity _ _ hj (by simp [odds]) (by simp [odds])

/-- The production zero-slope path leaves the centroid untouched.
    This optimisation is valid for a slot whose slope never changes. -/
def actual (a : Centroid) (j x : Nat) (k : Int) : Centroid × Nat :=
  if k=0 then (a,j) else
    let b:=add a x (variance j)
    (b,applyShift j k (signal b x))

theorem zeroSlope (a b : Centroid) (j x : Nat) (hj : j<512) :
    (actual a j x 0).1=a ∧
    (actual a j x 0).2=applyShift j 0 (signal (add b x (variance j)) x) := by
  refine ⟨rfl, ?_⟩
  change j = BracketOdds.tilt (odds _) j
  exact (BracketOdds.identity _ _ hj (by simp [odds]) (by simp [odds])).symm

end TSPred.ExposureShift
