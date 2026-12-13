module
public import TSPred.BracketOdds
@[expose] public section
namespace TSPred.EdgeEvidence
open BracketOdds

/-- Zero support at the initial and far ends of the left or top border.
    Missing borders contribute zero, as in the native skip context. -/
inductive Border where
  | absent
  | samples (first last : Bool)
  deriving Repr

def vote : Border → Nat
  | .absent => 0
  | .samples a b => a.toNat+b.toNat

def possible : Border → Nat
  | .absent => 0
  | .samples _ _ => 1

def evidence (left top : Border) (context : Nat) : Int :=
  (vote left : Int) + vote top - 2*context

theorem bounds (left top : Border) (k : Nat) (h : k ≤ possible left+possible top) :
    -4 ≤ evidence left top k ∧ evidence left top k ≤ 4 := by
  cases left <;> cases top <;> simp [possible,evidence,vote] at * <;> grind [Bool.toNat]

theorem symmetric (l t : Border) (k : Nat) : evidence l t k = evidence t l k := by
  unfold evidence
  omega

def first : Border → Nat
  | .absent => 0
  | .samples a _ => a.toNat

def last : Border → Nat
  | .absent => 0
  | .samples _ b => b.toNat

def innovation (l t : Border) (k : Nat) : Int :=
  (last l : Int) + last t - k

/-- Removing the initial residual samples already correlated with the
    skip context leaves just the additional end of each boundary. -/
theorem decomposition (l t : Border) (k : Nat) :
    evidence l t k = (first l : Int) + first t - k + innovation l t k := by
  cases l <;> cases t <;> simp [evidence,first,last,vote,innovation] <;> omega

theorem innovation_bounds (l t : Border) (k : Nat) (h : k ≤ 2) :
    -2 ≤ innovation l t k ∧ innovation l t k ≤ 2 := by
  cases l <;> cases t <;> simp [last,innovation] <;> grind [Bool.toNat]

/-- For an affine conditional mean the two endpoint average integrates
    an edge exactly. Individual binary samples need not be affine. -/
def slope (a b : Int) (n i : Nat) := a*((n:Int)-i)+b*i

theorem mirror_pair (a b : Int) (n i : Nat) (h : i ≤ n) :
    slope a b n i + slope a b n (n-i) = slope a b n 0 + slope a b n n := by
  unfold slope
  rw [Int.natCast_sub h]
  grind

theorem affine_sum (a b : Int) (n : Nat) :
    2*((List.range (n+1)).map (slope a b n)).sum =
       ((n:Int)+1)*(slope a b n 0 + slope a b n n) := by
  have aux (m : Nat) :
      2*((List.range m).map (slope a b n)).sum =
        (m:Int)*(2*a*n + (b-a)*((m:Int)-1)) := by
    induction m with
    | zero => simp
    | succ m ih =>
      rw [List.range_succ, List.map_append, List.sum_append]
      simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil,
                 Int.natCast_add, Int.cast_ofNat_Int]
      unfold slope at *
      grind
  rw [aux]
  unfold slope
  simp only [Int.natCast_add,Int.cast_ofNat_Int]
  grind

/-- Reflect negative innovations, sharing one odds magnitude. Enforce
    nonnegative slope by clipping the fitted numerator at the midpoint. -/
def accumulate (m : Mass) (d : Int) (row : Nat) (bit : Bool) :=
  if d=0 then m else if d>0 then train m row bit else train m (511-row) (!bit)

def monotone (m : Mass) : Mass :=
  if m.up ≥ m.down then m else ⟨m.down,m.down⟩

def corrected (m : Mass) (d : Int) (j : Nat) :=
  let v := monotone m
  if d=0 then j else if d>0 then tilt v j else tilt ⟨v.down,v.up⟩ j

theorem reflected (m : Mass) (j : Nat) (h : j < 512) :
    accumulate m (-1) j false = ⟨m.up + (2*j+1),m.down⟩ ∧
    accumulate m (-1) j true = ⟨m.up,m.down+(1023-2*j)⟩ := by
  simp [accumulate,train, show 1023-2*(511-j) = 2*j+1 by omega,
        show 2*(511-j)+1 = 1023-2*j by omega]

/-- The constrained empirical optimum for a fitted probability below one
    half is one half. Comparing probabilities with even denominator 2d. -/
theorem clip_optimal (a b d x : Int) (ha : 0≤a) (hb : a≤b) (hd : 0≤d) (hx : d≤x) :
    score a b d (2*d) ≤ score a b x (2*d) := by
  have e : score a b x (2*d) - score a b d (2*d) =
      (x-d)*((a+b)*(x-d) + 2*d*(b-a)) := by unfold score; grind
  have u := Int.mul_nonneg (show 0≤a+b by omega) (show 0≤x-d by omega)
  have v := Int.mul_nonneg (show 0≤2*d by omega) (show 0≤b-a by omega)
  have w := Int.mul_nonneg (show 0≤x-d by omega) (Int.add_nonneg u v)
  omega

theorem legal (m : Mass) (d : Int) (j : Nat) (h : j<512) (p : 0<m.down) :
    corrected m d j < 512 := by
  have a : 0 < (monotone m).up := by
    unfold monotone
    split
    · omega
    · exact p
  have b : 0 < (monotone m).down := by unfold monotone; split <;> exact p
  unfold corrected
  split
  · exact h
  · split
    · exact row_valid _ _ h b
    · exact row_valid _ _ h a

end TSPred.EdgeEvidence
