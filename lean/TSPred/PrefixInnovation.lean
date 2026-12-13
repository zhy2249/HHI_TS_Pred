module
public import TSPred.FixedTrace
@[expose] public section
namespace TSPred.PrefixInnovation

/-- One TS pass-1 explicit significance symbol. j is the R92 arithmetic
    row after the suffix adjustment, never the counterfactual output. -/
structure Event where
  j : Int
  bit : Bool

structure State where
  hits : Nat := 0
  score : Int := 0
  deriving Repr, Inhabited

def prob (j : Int) := 2*j+1
def variance (j : Int) := prob j * (1024-prob j)
def residual (e : Event) := (if e.bit then 1024 else 0) - prob e.j
def advance (s : State) (e : Event) : State :=
  ⟨s.hits+e.bit.toNat,s.score+residual e⟩

theorem prefixSum (s : State) (xs : List Event) :
    (xs.foldl advance s).score = s.score+(xs.map residual).sum ∧
    (xs.foldl advance s).hits = s.hits+(xs.map (fun e => e.bit.toNat)).sum := by
  induction xs generalizing s with
  | nil => simp
  | cons e xs ih =>
    simp only [List.foldl_cons,List.map_cons,List.sum_cons]
    rw [(ih (advance s e)).1,(ih (advance s e)).2]
    simp only [advance]
    omega

/-- Conditional on the entire known prefix (including whether a
    first hit occurred), a calibrated R92 row has zero expected score
    increment and zero predictable covariance. No i.i.d. premise. -/
theorem nullMoment (j s : Int) :
    (1024-prob j)*(s*residual ⟨j,false⟩) + prob j*(s*residual ⟨j,true⟩) = 0 ∧
    (1024-prob j)*(residual ⟨j,false⟩)^2 + prob j*(residual ⟨j,true⟩)^2 =
      1024*variance j := by
  simp only [residual,variance,Bool.false_eq_true,↓reduceIte]
  grind

theorem scoreExpansion (s : State) (e : Event) :
    (advance s e).score^2 - s.score^2 - residual e ^ 2 = 2*s.score*residual e := by
  unfold advance
  grind

/-- Use a single regression slope. Corrections are expressed in
    1/1024 probability units and weighted by the conditional variance.
    The reduced loss is the difference before final rounding and clipping. -/
def M : Int := 4294967296
def objective (u v k : Int) := v*k*k - 2*M*u*k
def cov (s : State) (e : Event) :=
  if s.hits=0 then 0 else s.score*residual e
def norm (s : State) (j : Int) :=
  if s.hits=0 then 0 else s.score^2*variance j
def shift (s : State) (j k : Int) :=
  if s.hits=0 then 0 else k*s.score*variance j

theorem perEvent (s : State) (e : Event) (k : Int) :
    (M*residual e - shift s e.j k)^2 - (M*residual e)^2 =
    variance e.j * objective (cov s e) (norm s e.j) k := by
  unfold shift objective cov norm
  split <;> grind

theorem additive (a b u v k : Int) :
    objective (a+u) (b+v) k = objective a b k + objective u v k := by
  unfold objective
  grind

def certificate (u v k : Int) :=
  0<v ∧ v*(2*k-1) ≤ 2*M*u ∧ 2*M*u ≤ v*(2*k+1)

/-- Check a nearest integer slope, including either sign of covariance. -/
theorem optimum {u v k : Int} (valid : certificate u v k) (t : Int) :
    objective u v k ≤ objective u v t := by
  obtain ⟨pos,left,right⟩:=valid
  have eq : objective u v t - objective u v k =
      (t-k)*(v*(t+k)-2*M*u) := by unfold objective; grind
  rcases Int.lt_trichotomy k t with lt|rfl|gt
  · have h:=Int.mul_le_mul_of_nonneg_left (show 2*k+1≤t+k by omega) (show 0≤v by omega)
    have := Int.mul_nonneg (show 0≤t-k by omega) (show 0≤v*(t+k)-2*M*u by omega)
    omega
  · exact Int.le_refl _
  · have h:=Int.mul_le_mul_of_nonneg_left (show t+k≤2*k-1 by omega) (show 0≤v by omega)
    have := Int.mul_nonneg_of_nonpos_of_nonpos (show t-k≤0 by omega) (show v*(t+k)-2*M*u≤0 by omega)
    omega

def roundRow (x : Int) :=
  if x<0 then -((-x+M)/(2*M)) else (x+M)/(2*M)
def target (s : State) (j k : Int) := max 0 (min 511 (j + roundRow (shift s j k)))

theorem precision (x : Int) :
    -M ≤ 2*M*roundRow x - x ∧ 2*M*roundRow x - x ≤ M := by
  unfold roundRow M
  split <;> omega

theorem legal (s : State) (j k : Int) : 0 ≤ target s j k ∧ target s j k < 512 := by
  unfold target
  omega

theorem first (s : State) (j k : Int) (h : s.hits=0) (hj : 0≤j ∧ j<512) :
    target s j k = j := by
  simp only [target,shift,h,↓reduceIte,roundRow,M]
  omega

theorem varianceRange (j : Int) (lo : 0≤j) (hi : j<512) :
    0 < variance j ∧ variance j ≤ 262144 := by
  have m : 1 ≤ prob j ∧ prob j ≤ 1023 := by unfold prob; omega
  have a:=Int.mul_pos m.1 (show 0<1024-prob j by omega)
  have b : 0≤(prob j-512)*(prob j-512) := by
    by_cases h : 0≤prob j-512
    · exact Int.mul_nonneg h h
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  unfold variance
  grind

theorem scoreRange (xs : List Event) (h : ∀ e ∈ xs, 0≤e.j ∧ e.j<512) :
    ((xs.map residual).sum).natAbs ≤ 1023*xs.length := by
  induction xs with
  | nil => simp
  | cons e xs ih =>
    have a:=h e (by simp)
    have b:=ih (fun x hx => h x (by simp [hx]))
    have sm : (residual e).natAbs≤1023 := by unfold residual prob; split <;> omega
    simp only [List.map_cons,List.sum_cons,List.length_cons]
    omega

theorem safe64 (j s k : Int) (hj : 0≤j ∧ j<512)
    (hs : s.natAbs ≤ 15*1023) (hk : k.natAbs ≤ 1073741824) :
    (k*s*variance j).natAbs + 4294967296 < 2^63 := by
  have v:=varianceRange j hj.1 hj.2
  rw [Int.natAbs_mul,Int.natAbs_mul]
  have p:=Nat.mul_le_mul (Nat.mul_le_mul hk hs) (show (variance j).natAbs≤262144 by omega)
  omega

end TSPred.PrefixInnovation
