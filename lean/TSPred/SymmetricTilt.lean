module
public import TSPred.JointBorder
@[expose] public section
namespace TSPred.SymmetricTilt

/-- R135 deltas are signed in units of U. Nonzero tails remain
    strictly positive only when the magnitude is below 2U. -/
def U : Int := 4194304
def mass (d : Int) : BracketOdds.Mass :=
  ⟨(2*U+d).toNat,(2*U-d).toNat⟩
def row (j : Nat) (d : Int) := BracketOdds.tilt (mass d) j

theorem reciprocal (d : Int) :
    (mass d).up=(mass (-d)).down ∧ (mass d).down=(mass (-d)).up := by
  unfold mass
  simp [Int.sub_eq_add_neg]

/-- Two affine masses have equal intercept 2u. Reciprocal symmetry
    is imposed by exchanging the two masses at the opposite sign.
    The linear coefficient of their ratio at 0 must be 1/u. -/
theorem unique (a b : Int) (swap : a = -b) (unit : a-b=2) :
    a=1 ∧ b= -1 := by omega

/-- Compare the magnitude of the direction-favouring odds with
    1 + x/u + x²/(2u²) using integer cross products. The original
    miss is quadratic. The symmetric tilt misses by a cubic term. -/
theorem remainders (u x : Int) :
    (2*u^2+2*u*x+x^2)*u-2*u^2*(u+x)=u*x^2 ∧
    2*u^2*(2*u+x)-(2*u^2+2*u*x+x^2)*(2*u-x)=x^3 := by
  constructor <;> grind

theorem improved (u x : Int) (lo : 0≤x) (hi : x≤u) :
    x^3 ≤ x^2*(2*u-x) := by
  have p:=Int.mul_nonneg lo lo
  have q:=Int.mul_le_mul_of_nonneg_left (show x≤2*u-x by omega) p
  grind

/-- Expand the actual normalized midpoint before quantization.
    The second-order term is controlled by imbalance of the row.
    No real-log approximation is assumed in this identity. -/
theorem midpoint (u d p : Int) :
    let den:=p*(2*u+d)+(1024-p)*(2*u-d)
    let v:=p*(1024-p)
    (1024*p*(2*u+d)-p*den)*(2048*u)^2 -
      (2*v*d*(2048*u)-2*v*d^2*(2*p-1024))*den =
    2*v*d^3*(2*p-1024)^2 := by
  dsimp only
  grind

theorem safe (j : Nat) (d : Int) (hj : j<512) (h : -2*U<d ∧ d<2*U) :
    0<(mass d).up ∧ 0<(mass d).down ∧ row j d<512 ∧
      512*BracketOdds.yes (mass d) j<2^64 ∧ BracketOdds.total (mass d) j<2^64 := by
  unfold U at h
  exact ⟨by unfold mass U;simp;omega,by unfold mass U;simp;omega,
    BracketOdds.row_valid _ _ hj (by unfold mass U;simp;omega),
    BracketOdds.wide _ _ hj (by unfold mass U;simp;omega) (by unfold mass U;simp;omega)⟩

theorem identity (j : Nat) (h : j<512) : row j 0=j :=
  BracketOdds.identity _ _ h rfl (by decide)

end TSPred.SymmetricTilt
