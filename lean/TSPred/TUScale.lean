module
public import TSPred.LastMagnitude

/-! R27. A latent positive/negative one-bit odds change within an original TU.
    Both levels are causal: the inner weights reset at the TU, the outer gate
    competes with the native model for the whole entropy substream. -/
@[expose] public section
namespace TSPred.TUScale
open TSPred.LastMagnitude

def low (p : Nat) := max 1 (roundDiv (p*grid) (2*grid-p))
def high (p : Nat) := min (grid-1) (roundDiv (2*p*grid) (grid+p))
def initial (p : Nat) := roundDiv (weights*(grid+p)) (3*grid)

def mixed (w a b : Nat) := roundDiv (mixture w a b) weights

def updateWeight (w a c : Nat) (b : Bool) :=
  let ac := charge a b
  let cc := charge c b
  min (weights-1) (max 1 (roundDiv (w*cc*weights) (mixture w ac cc)))

def selectRaw (parent q : Nat) := if parent/64=q/64 then parent else q

def predictions (fresh : Bool) (inner outer raw : Nat) :=
  let p:=unit raw
  let l:=low p
  let h:=high p
  let w:=if fresh then initial p else inner
  let localP:=if fresh then raw else selectRaw raw (mixed w l h)
  (w,l,h,localP,selectRaw raw (mixed outer p (unit localP)))

/-- The endpoint odds are exactly half and double for the rational probabilities
    p/(2Q-p) and 2p/(Q+p). The unbiased dense prior is (Q+p)/(3Q):
    multiplying the two denominators by their complementary prior factors
    cancels them and leaves 3p. No bit of the current observation is used. -/
theorem unbiased_masses (q p : Nat) (inside : p ≤ q) :
    (2*q-p)+(q+p)=3*q ∧ p+2*p=3*p := by omega

theorem unbiased_probability (q p : Int) (positive : 0 < p) (inside : p < q) :
    0 < (3*q)*(2*q-p)*(q+p) ∧
    ((2*q-p)*p*(q+p)+(q+p)*(2*p)*(2*q-p))*q = p*(3*q)*(2*q-p)*(q+p) := by
  constructor
  · exact Int.mul_pos (Int.mul_pos (by omega) (by omega)) (by omega)
  · grind

/-- The odds ratio of the two latent hypotheses changes by a factor 4 between
    observing a ONE and observing a ZERO, with the same known current p. -/
theorem odds_ratio_binary (q p : Int) :
    (2*p)*(2*q-2*p) = 4*(p*(q-p)) := by grind

theorem no_inherited_sign (p : Nat) (_ok : p < grid) (w : Nat) (legal : w ≤ weights) :
    (predictions true 0 w p).2.2.2.2 = p := by
  have a : mixed w (unit p) (unit p) = unit p := by
    unfold mixed mixture
    rw [← Nat.add_mul,show weights-w+w=weights by omega]
    unfold roundDiv weights
    omega
  simp only [predictions,↓reduceIte,a,selectRaw]
  have idx : unit p/64 = p/64 := by unfold unit;omega
  simp [idx]

/-- Q-scaled residual score. Drift separates TU persistence from one-bin
    probability bias, without equating an aggregate correlation with a saving. -/
def residual (q p : Int) (b : Bool) := (if b then q else 0)-p

theorem dispersion_increment (q p s : Int) (b : Bool) :
    let r:=residual q p b
    (s+r)*(s+r)-s*s-p*(q-p) = 2*s*r+(q-2*p)*r := by
  cases b <;> simp only [residual,↓reduceIte] <;> grind

theorem calibrated_drift (q p s : Int) :
    p*((2*s+q-2*p)*(q-p))+(q-p)*((2*s+q-2*p)*(-p))=0 := by grind

theorem machine_numerator (w a c : Nat) (hw : w ≤ weights) (ha : a ≤ grid) (hc : c ≤ grid) :
    w*c*weights + mixture w a c / 2 < 2^64 := by
  have prod := Nat.mul_le_mul hw hc
  have top := Nat.mul_le_mul_right weights prod
  have den : mixture w a c ≤ weights*grid := by
    have a0 := Nat.mul_le_mul_left (weights-w) ha
    have c0 := Nat.mul_le_mul_left w hc
    have eq : (weights-w)*grid+w*grid=weights*grid := by rw [←Nat.add_mul,show weights-w+w=weights by omega]
    unfold mixture;omega
  unfold grid weights at *
  omega

end TSPred.TUScale
