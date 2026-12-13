module
public import TSPred.HistoryProjection
public import TSPred.ArithmeticCost
@[expose] public section
namespace TSPred.BracketOdds

/-- RPL entries have already passed same-layer, complete-grid, exact POC
    and picture geometry checks. Delta = reference POC − current POC.
    Hits counts grid bytes with any nonzero residual in the current CU. -/
structure View where
  delta : Int
  hits : Nat
  deriving Repr, Inhabited

structure Pair where
  left : Option View := none
  right : Option View := none
  deriving Inhabited

def nearer (v : View) (opt : Option View) :=
  match opt with
  | none => some v
  | some old => if v.delta.natAbs < old.delta.natAbs then some v else opt

def insert (s : Pair) (v : View) : Pair :=
  if v.delta < 0 then { s with left := nearer v s.left }
  else if v.delta > 0 then { s with right := nearer v s.right }
  else s

def select (xs : List View) := xs.foldl insert {}

/-- With only earlier displayed pictures, the additional rule is inactive,
    regardless of RPL order, repeated entries and unequal reference spacing. -/
theorem no_future (xs : List View) (s : Pair) (h : ∀ v ∈ xs, v.delta ≤ 0) :
    (xs.foldl insert s).right = s.right := by
  induction xs generalizing s with
  | nil => rfl
  | cons v vs ih =>
    rw [List.foldl_cons, ih _ (fun w hw => h w (by simp [hw]))]
    have hv := h v (by simp)
    unfold insert
    split
    · rfl
    · simp [show ¬ v.delta > 0 by omega]

def present (k : Nat) : Nat := if k=0 then 0 else 1

/-- The nearest past picture at distance 1 has already influenced R82.
    Retain its orientation. Otherwise use exchangeable endpoints. -/
def group (s : Pair) : Option Nat :=
  match s.left, s.right with
  | some a, some b =>
    if a.delta < 0 ∧ -a.delta = b.delta then
      if a.delta = -1 then some (2*present a.hits + present b.hits)
      else some (4 + present a.hits + present b.hits)
    else none
  | _, _ => none

theorem group_bound (s : Pair) (i : Nat) (h : group s = some i) : i < 7 := by
  unfold group present at h
  split at h <;> grind

structure Mass where
  up : Nat
  down : Nat
  deriving Repr, Inhabited

/-- Pair an observed skip bit with a virtual Bernoulli draw of rate
    p/1024 from the pre-existing R82 row. Integrate out that draw exactly.
    Each side starts at half one discordant sample, in units of 1/1024. -/
def seed : Mass := ⟨512,512⟩
def train (m : Mass) (row : Nat) (y : Bool) : Mass :=
  if y then {m with up := m.up + (1023-2*row)}
  else {m with down := m.down + (2*row+1)}

theorem train_positive (m : Mass) (r : Nat) (y : Bool)
    (a : 0 < m.up) (b : 0 < m.down) :
    0 < (train m r y).up ∧ 0 < (train m r y).down := by
  cases y <;> simp [train] <;> omega

/-- If the true success mass is a*p and the failure mass is b*z, the
    two discordant events have ratio a:b for every native row p:z.
    No distributional assumption on the population of rows is necessary. -/
theorem discordance (p z a b : Nat) :
    (a*p*z)*(a+b) = a*((a*p)*z+(b*z)*p) := by grind

/-- Conversely the equation obtained by balancing the expected discordant
    counts uniquely recovers the tilted odds (expressed by cross-products). -/
theorem balance (p z a b success failure : Nat) :
    success*z*b = failure*p*a ↔
    success*(a*p+b*z) = (success+failure)*(a*p) := by
  rw [Nat.mul_add, Nat.add_mul, Nat.add_left_cancel_iff]
  rw [show success*(b*z)=success*z*b by ac_rfl,
      show failure*(a*p)=failure*p*a by ac_rfl]

def score (a b x d : Int) := a*(d-x)^2+b*x^2

/-- For denominator d=a+b the fitted mass a is an exact minimum of
    half-count regularized discordant squared loss. No claim on BD or J. -/
theorem excess (a b x : Int) :
    score a b x (a+b) - score a b a (a+b) = (a+b)*(x-a)^2 := by
  unfold score
  grind

theorem optimal (a b x : Int) (ha : 0 < a) (hb : 0 < b) :
    score a b a (a+b) ≤ score a b x (a+b) := by
  have nn := Int.mul_nonneg (show 0 ≤ a+b by omega)
    (show 0 ≤ (x-a)^2 by
      have h : (x-a)^2=(x-a)*(x-a) := by grind
      rw [h]
      by_cases p : x-a ≥ 0
      · exact Int.mul_nonneg p p
      · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega))
  have e := excess a b x
  omega

def yes (m : Mass) (r : Nat) := m.up * (2*r+1)
def no (m : Mass) (r : Nat) := m.down * (1023-2*r)
def total (m : Mass) (r : Nat) := yes m r + no m r
def tilt (m : Mass) (r : Nat) := 512 * yes m r / total m r

theorem row_valid (m : Mass) (r : Nat) (hr : r < 512) (hd : 0 < m.down) :
    tilt m r < 512 := by
  have h : 0 < no m r := Nat.mul_pos hd (by omega)
  unfold tilt total
  exact (Nat.div_lt_iff_lt_mul (by omega)).mpr (by omega)

theorem identity (m : Mass) (r : Nat) (hr : r < 512) (same : m.up=m.down)
    (pos : 0<m.down) : tilt m r = r := by
  have d : total m r = 1024*m.down := by
    unfold total yes no
    rw [same, ← Nat.mul_add,show 2*r+1+(1023-2*r)=1024 by omega,Nat.mul_comm]
  unfold tilt yes
  rw [d,same, show 512*(m.down*(2*r+1)) = 1024*m.down*r + 512*m.down by grind,
      Nat.mul_add_div (by omega : 0<1024*m.down),Nat.div_eq_of_lt (by omega : 512*m.down < 1024*m.down)]
  simp

/-- Q10 midpoint projection, including ties. Both the exact odds and row
    centres are compared in units of 1/(1024*total). -/
theorem midpoint_minimum (m : Mass) (r other : Nat) (hd : 0 < total m r) :
    HistoryProjection.squared (1024*(yes m r : Int)) (total m r) (tilt m r) ≤
    HistoryProjection.squared (1024*(yes m r : Int)) (total m r) other := by
  let w := total m r
  let a := yes m r
  let e := (512*a)%w
  let q := tilt m r
  have he : e < w := Nat.mod_lt _ hd
  have eq : e+w*q=512*a := Nat.mod_add_div (512*a) w
  have lifted := congrArg Int.ofNat eq
  simp only [Int.ofNat_eq_natCast,Int.natCast_add,Int.natCast_mul,Int.cast_ofNat_Int] at lifted
  have pos : 0 < w := hd
  have h := HistoryProjection.nearest_cell (w:Int) (2*(e:Int)) ((other:Int)-(q:Int))
    (by omega) (by omega) (by omega)
  change HistoryProjection.squared (1024*(a:Int)) (w:Int) (q:Int) ≤
    HistoryProjection.squared (1024*(a:Int)) (w:Int) (other:Int)
  unfold HistoryProjection.squared
  have x : 1024*(a:Int)-(2*(q:Int)+1)*(w:Int) = 2*(e:Int)-(w:Int) := by grind
  have y : 1024*(a:Int)-(2*(other:Int)+1)*(w:Int) =
      2*(e:Int)-(w:Int)-2*(w:Int)*((other:Int)-(q:Int)) := by grind
  rw [x,y]
  exact h

def predict (table : Nat → Mass) (xs : List View) (r : Nat) :=
  match group (select xs) with
  | some i => tilt (table i) r
  | none => r

theorem low_delay (table : Nat → Mass) (xs : List View) (r : Nat)
    (past : ∀ v ∈ xs, v.delta ≤ 0) : predict table xs r = r := by
  have h : (select xs).right = none := no_future xs {} past
  simp [predict,group,h]

/-- All compile-time table products and the denominator fit uint64_t.
    The bound is also checked by the frozen table generator. -/
theorem wide (m : Mass) (r : Nat) (hr : r < 512)
    (up : m.up < 2^40) (down : m.down < 2^40) :
    512*yes m r < 2^64 ∧ total m r < 2^64 := by
  have a := Nat.mul_le_mul_left m.up (show 2*r+1 ≤ 1023 by omega)
  have b := Nat.mul_le_mul_left m.down (show 1023-2*r ≤ 1023 by omega)
  unfold total yes no
  omega

theorem legal (table : Nat → Mass) (xs : List View) (r : Nat)
    (hr : r < 512) (hd : ∀ i, 0 < (table i).down) :
    predict table xs r < 512 := by
  unfold predict
  split
  · exact row_valid _ r hr (hd _)
  · exact hr

def lps (j range : Nat) := (range * min j (511-j))/512+1
def mps (j : Nat) : Bool := decide (256 ≤ j)
def width (j range : Nat) (y : Bool) :=
  if y=mps j then range-lps j range else lps j range
def offset (j range : Nat) (y : Bool) :=
  if y=mps j then 0 else range-lps j range
def read (j range code : Nat) : Bool :=
  if code < range-lps j range then mps j else !(mps j)

/-- Projected CABAC range coordinates before renormalization. The real
    reader compares its value register to (range − lps) << 7, so code
    denotes the register divided by 128. Within each emitted subinterval
    the same regular bin is read and the native state update is identical. -/
theorem synchronized (j range inner : Nat) (y : Bool) (m : NativePartition.Model)
    (legalRange : 64 ≤ range ∧ range ≤ 510) (hj : j < 512)
    (inside : inner < width j range y) :
    let code := offset j range y + inner
    code < range ∧ read j range code = y ∧
    NativePartition.step m (read j range code) = NativePartition.step m y := by
  have ub := Nat.mul_le_mul_left range (show min j (511-j) ≤ 255 by omega)
  have small : lps j range < range := by unfold lps; omega
  have h : offset j range y + inner < range ∧
      read j range (offset j range y + inner) = y := by
    by_cases hy : y = mps j
    · simp [hy,width,offset] at inside ⊢
      simp [read,inside]
      omega
    · have neg : (!(mps j)) = y := by cases y <;> cases h : mps j <;> simp_all
      simp [width,hy] at inside
      simp only [offset,hy,↓reduceIte,read]
      constructor
      · omega
      · rw [ite_eq_right (by omega)]
        exact neg
  exact ⟨h.1,h.2,congrArg (NativePartition.step m) h.2⟩

theorem price_change (z o c₀ c₁ d₀ d₁ : Int) :
    (z*d₀+o*d₁)-(z*c₀+o*c₁) = z*(d₀-c₀)+o*(d₁-c₁) := by grind

end TSPred.BracketOdds
