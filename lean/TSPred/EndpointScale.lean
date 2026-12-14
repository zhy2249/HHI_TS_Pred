module
public import TSPred.SilentCentre
public import TSPred.BracketOdds
@[expose] public section
namespace TSPred.EndpointScale

/-- At a fixed side and a fixed skip outcome, a/d is the probability
    of a silent half-region. A hit means at least one nonzero site. -/
def mass (a d : Nat) (empty : Bool) := if empty then a else d-a
def change (a d : Nat) (empty : Bool) := if empty then a else d+a

theorem doubled (a d : Nat) (h : a≤d) (empty : Bool) :
    mass (a*a) (d*d) empty=mass a d empty * change a d empty := by
  cases empty
  · exact TSSelection.doubleDifference a d h
  · rfl

/-- The log-odds increment after a doubling is nonnegative for hits
    as well as for silence, and is largest for the silent observation.
    The two hypotheses use the same mass scale d. -/
theorem compare (a b d : Nat) (le : b≤a) (empty : Bool) :
    change b d empty ≤ change a d empty ∧
    change a d empty * b ≤ change b d empty * a := by
  have p:=Nat.mul_le_mul_left d le
  cases empty <;> simp [change] <;> grind

/-- With conditionally independent identical endpoints, the odds
    multipliers for 0,1,2 silent observations form a geometric sequence. -/
def two (a d s : Nat) := if s=0 then (d+a)^2 else if s=1 then (d+a)*a else a^2

theorem spacing (a d : Nat) : two a d 1 ^ 2 = two a d 0 * two a d 2 := by
  simp [two]
  grind

theorem order (a b d : Nat) (le : b≤a) :
    two b d 0 ≤ two a d 0 ∧
    two a d 0 * two b d 1 ≤ two b d 0 * two a d 1 ∧
    two a d 1 * two b d 2 ≤ two b d 1 * two a d 2 := by
  have p:=(compare a b d le false).2
  have q:=Nat.pow_le_pow_left (show d+b≤d+a by omega) 2
  simp only [change, Bool.false_eq_true, ↓reduceIte] at p
  have u:=Nat.mul_le_mul_left ((d+a)*(d+b)) p
  have v:=Nat.mul_le_mul_left (a*b) p
  simp [two]
  grind

/-- R85 cell: 0..3 distinguish left and right at distance one. 4..6
    use only the number of hits at greater distance. 7 is a bypass. -/
def label (dl dr : Nat) (l r : Int) :=
  if dl=0 ∨ dl≠dr then 7
  else if dl=1 then 2*(decide (l>0)).toNat+(decide (r>0)).toNat
  else 4+(decide (l>0)).toNat+(decide (r>0)).toNat

def multiplicity (g : Nat) :=
  if g=0 ∨ g=4 then 2 else if g=1 ∨ g=2 ∨ g=5 then 1 else 0

def unseen (g : Nat) :=
  if g<4 then (if g=0 ∨ g=2 then 1 else 0) else multiplicity g

theorem endpoint (dl dr : Nat) (l r : Int) (h : dl=dr) (p : 0<dl)
    (a : 0≤l) (b : 0≤r) :
    let g:=label dl dr l r
    g<7 ∧ multiplicity g = (decide (l=0)).toNat+(decide (r=0)).toNat ∧
    unseen g=(if dl=1 then (decide (r=0)).toNat else multiplicity g) := by
  simp only [label,multiplicity,unseen,Bool.toNat]
  grind

theorem oldBranch (dl dr : Nat) (l r : Int) (h : dl=0 ∨ dl≠dr) :
    label dl dr l r=7 ∧ multiplicity 7=0 ∧ unseen 7=0 := by
  simp [label,h,multiplicity,unseen]

/-- Multiplicity is constant within a picture and cell. The exact
    normal equations for a shared slope use m*U and m²*V. -/
theorem weightedObjective (m u v k : Int) :
    PrefixInnovation.objective u v (m*k) =
    PrefixInnovation.objective (m*u) (m*m*v) k := by
  unfold PrefixInnovation.objective;grind

theorem weightedOptimum (m u v k : Int) (t : Int) (ht : 0≤t)
    (cert : ExposureShift.certificate (m*u) (m*m*v) k) :
    PrefixInnovation.objective u v (m*k) ≤ PrefixInnovation.objective u v (m*t) := by
  rw [weightedObjective,weightedObjective]
  exact ExposureShift.minimum cert t ht

/-- Causal per-picture state. All intervention branches take the
    original R126 final row, so the geometry accumulator is shared.
    Nothing is written on the bypass path. -/
def update (s : ExposureShift.Centroid) (sites j : Nat) :=
  ExposureShift.add s (64*sites.log2) (ExposureShift.variance j)

def response (c : ExposureShift.Centroid) (sites j : Nat) (k : Int) :=
  ExposureShift.applyShift j k (ExposureShift.signal c (64*sites.log2))

theorem first (sites j : Nat) (k : Int) (hj : j<512) :
    response (update {} sites j) sites j k=j := by
  unfold update response
  rw [ExposureShift.first _ _ (ExposureShift.boundedVariance j hj).1]
  exact ExposureShift.neutral _ _ hj

theorem zeroMult (c : ExposureShift.Centroid) (sites j : Nat) (hj : j<512) :
    response c sites j 0=j := by
  unfold response ExposureShift.applyShift
  exact BracketOdds.identity _ _ hj (by simp [ExposureShift.odds]) (by simp [ExposureShift.odds])

/-- At the same prefix and same current row the mean includes the
    current size. Its rounded increment cannot exceed the size increment. -/
theorem centeredOrder (c : ExposureShift.Centroid) (u v w : Nat) (p : 0<w) (h : u≤v) :
    ExposureShift.signal (ExposureShift.add c u w) u ≤
    ExposureShift.signal (ExposureShift.add c v w) v := by
  by_cases cut : c.w≥2^49
  · have a : ExposureShift.add c u w = ExposureShift.add {} u w := by simp [ExposureShift.add,cut]
    have b : ExposureShift.add c v w = ExposureShift.add {} v w := by simp [ExposureShift.add,cut]
    rw [a,b,ExposureShift.first _ _ p,ExposureShift.first _ _ p]
    exact Int.le_refl _
  let d:=c.w+w
  have pos : 0<d := by unfold d;omega
  have inc:=Nat.mul_le_mul_left (v-u) (show w≤d by unfold d;omega)
  rw [Nat.sub_mul] at inc
  have step : c.h+v*w+d/2 ≤ c.h+u*w+d/2+(v-u)*d := by omega
  have bound : (c.h+v*w+d/2)/d ≤ (c.h+u*w+d/2+(v-u)*d)/d :=
    Nat.div_le_div_right step
  rw [Nat.add_mul_div_right _ _ pos] at bound
  unfold d at bound
  simp only [ExposureShift.add,cut,↓reduceIte,ExposureShift.signal]
  generalize (c.h+v*w+(c.w+w)/2)/(c.w+w)=y at bound ⊢
  generalize (c.h+u*w+(c.w+w)/2)/(c.w+w)=x at bound ⊢
  omega

theorem ratioOrder (a b c d : Nat) (p : 0<b) (q : 0<d) (ord : a*d≤c*b) :
    a/b ≤ c/d := by
  apply (Nat.le_div_iff_mul_le q).mpr
  have bound:=Nat.mul_le_mul_right d (Nat.div_mul_le_self a b)
  rw [Nat.mul_right_comm] at bound
  exact Nat.le_of_mul_le_mul_right (Nat.le_trans bound ord) p

theorem rowOrder (j : Nat) (k s t : Int) (hj : j<512) (hk : 0≤k) (h : s≤t) :
    ExposureShift.applyShift j k s ≤ ExposureShift.applyShift j k t := by
  have le:=Int.mul_le_mul_of_nonneg_left h hk
  let a:=ExposureShift.odds (k*s)
  let b:=ExposureShift.odds (k*t)
  have up : a.up≤b.up := by unfold a b ExposureShift.odds; simp; omega
  have down : b.down≤a.down := by unfold a b ExposureShift.odds; simp; omega
  have pos (x : Int) : 0<BracketOdds.total (ExposureShift.odds x) j := by
    have m:=Nat.mul_pos (show 0<(ExposureShift.odds x).down by unfold ExposureShift.odds;simp;omega)
      (show 0<1023-2*j by omega)
    unfold BracketOdds.total BracketOdds.no
    omega
  have x : BracketOdds.yes a j ≤ BracketOdds.yes b j := Nat.mul_le_mul_right _ up
  have y : BracketOdds.no b j ≤ BracketOdds.no a j := Nat.mul_le_mul_right _ down
  change BracketOdds.tilt a j ≤ BracketOdds.tilt b j
  unfold BracketOdds.tilt
  apply ratioOrder _ _ _ _ (pos _) (pos _)
  have cross:=Nat.mul_le_mul_left 512 (Nat.mul_le_mul x y)
  unfold BracketOdds.total
  grind

end TSPred.EndpointScale
