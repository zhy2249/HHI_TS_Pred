module
public import TSPred.BorderMatch
@[expose] public section
namespace TSPred.JointBorder
open SilentTrials
open ExposureShift (Moments norm odds)
open PrefixInnovation (M)

/-- Two pre-observation signals. The first conditions on the number
    of trials, the second on the native skip and far votes as well.
    The centers come only from the two designated development clips. -/
def residual (a : Moments) (s : Nat) : Int :=
  if norm a ≤ 0 then 0 else 64*(s:Int)-center a

def input (e p : Array Moments) (l t : Int) (k : Nat) :=
  (residual e[cell 1 l t k]! (excess l t k),
   residual p[cell 2 l t k]! (BorderMatch.along l t))

structure Gram where
  a : Int := 0
  b : Int := 0
  c : Int := 0
  f : Int := 0
  g : Int := 0
  deriving Inhabited, DecidableEq

def add (s : Gram) (x z v r : Int) : Gram :=
  ⟨s.a+v*x*x,s.b+v*x*z,s.c+v*z*z,s.f+M*r*x,s.g+M*r*z⟩

def loss (s : Gram) (u w : Int) :=
  s.a*u^2+2*s.b*u*w+s.c*w^2-2*(s.f*u+s.g*w)

/-- v>0 for all 512 rows. The objective is a sum of changes in
    squared Q10 residual divided by v, with the fixed factor M². -/
theorem term (s : Gram) (x z v r u w : Int) :
    v*(loss (add s x z v r) u w-loss s u w)=
      (M*r-v*(u*x+w*z))^2-(M*r)^2 := by
  unfold add loss
  grind

def rx (s : Gram) (u w : Int) := 2*(s.a*u+s.b*w-s.f)
def rz (s : Gram) (u w : Int) := 2*(s.c*w+s.b*u-s.g)

/-- Sufficient certificate for a nonnegative cross moment. The
    verifier recomputes all five moments and tests both residual
    inequalities in the actual training data. -/
def certified (s : Gram) (u w : Int) :=
  0≤s.b ∧ -(s.a-s.b)≤rx s u w ∧ rx s u w≤s.a-s.b ∧
           -(s.c-s.b)≤rz s u w ∧ rz s u w≤s.c-s.b

theorem lattice (a r i : Int) (lo : -a≤r) (hi : r≤a) : 0≤a*i^2+r*i := by
  have h : 0≤a := by omega
  by_cases p : 0≤i
  · by_cases t : i=0
    · simp [t]
    have z:=Int.mul_nonneg h (show 0≤i-1 by omega)
    rw [Int.mul_sub,Int.mul_one] at z
    have q:=Int.mul_nonneg (show 0≤a*i+r by omega) p
    grind
  · have z:=Int.mul_nonneg h (show 0≤-i-1 by omega)
    rw [Int.mul_sub,Int.mul_one,Int.mul_neg] at z
    have q:=Int.mul_nonneg_of_nonpos_of_nonpos (show a*i+r≤0 by omega) (show i≤0 by omega)
    grind

theorem splitLoss (s : Gram) (u w i j : Int) :
    loss s (u+i) (w+j)-loss s u w =
      ((s.a-s.b)*i^2+rx s u w*i) + ((s.c-s.b)*j^2+rz s u w*j) + s.b*(i+j)^2 := by
  unfold loss rx rz
  grind

theorem best (s : Gram) (u w : Int) (h : certified s u w) (a b : Int) :
    loss s u w ≤ loss s a b := by
  obtain ⟨p,q,r,t,v⟩:=h
  have e:=lattice _ _ (a-u) q r
  have f:=lattice _ _ (b-w) t v
  have g:=lattice s.b 0 (a-u+(b-w)) (by omega) p
  simp only [Int.zero_mul,Int.add_zero] at g
  have z:=splitLoss s u w (a-u) (b-w)
  rw [show u+(a-u)=a by omega,show w+(b-w)=b by omega] at z
  omega

def delta (u w x z : Int) := u*x+w*z
def row (j : Nat) (d : Int) := BracketOdds.tilt (odds d) j

theorem fits (u w x z : Int) (hu : 0≤u ∧ u≤2^24) (hw : 0≤w ∧ w≤2^24)
    (hx : -128≤x ∧ x≤128) (hz : -128≤z ∧ z≤128) :
    -2^32≤delta u w x z ∧ delta u w x z≤2^32 := by
  have p:=Int.mul_le_mul_of_nonneg_left hx.1 hu.1
  have q:=Int.mul_le_mul_of_nonneg_left hx.2 hu.1
  have r:=Int.mul_le_mul_of_nonneg_left hz.1 hw.1
  have s:=Int.mul_le_mul_of_nonneg_left hz.2 hw.1
  unfold delta
  omega

theorem safe (j : Nat) (d : Int) (hj : j<512) (hd : -2^34≤d ∧ d≤2^34) :
    row j d<512 ∧ 512*BracketOdds.yes (odds d) j<2^64 ∧
    BracketOdds.total (odds d) j<2^64 :=
  ⟨BracketOdds.row_valid _ _ hj (by unfold odds;simp;omega),
   BracketOdds.wide _ _ hj (by unfold odds;simp;omega) (by unfold odds;simp;omega)⟩

theorem noChange (j : Nat) (hj : j<512) : row j 0=j :=
  BracketOdds.identity _ _ hj rfl (by decide)

end TSPred.JointBorder
