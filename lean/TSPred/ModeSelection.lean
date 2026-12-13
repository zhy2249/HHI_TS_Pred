module
public import TSPred.TSSelection
@[expose] public section
namespace TSPred.ModeSelection
open BracketOdds (Mass)

/-- Before the flag: only luma in non-I slices. Mode 2 includes any
    non-intra CU, without assuming it is an ordinary translational inter. -/
def mode (ip si : Bool) : Nat := if si then 0 else if ip then 1 else 2

def upper (x y : Mass) :=
  if x.up*y.down < y.up*x.down then y else x

def below (x y : Mass) := x.up*y.down ≤ y.up*x.down

theorem both (x y : Mass) : below x (upper x y) ∧ below y (upper x y) := by
  unfold upper below
  split <;> omega

/-- Mixing strata with arbitrary nonnegative weights retains the upper
    odds bound. The test video need not have the development proportions. -/
theorem pooled (x y m : Mass) (a b : Nat) (hx : below x m) (hy : below y m) :
    below ⟨a*x.up+b*y.up,a*x.down+b*y.down⟩ m := by
  unfold below at *
  simp only [Nat.add_mul,Nat.mul_add,Nat.mul_assoc]
  rw [Nat.mul_left_comm m.up a x.down,Nat.mul_left_comm m.up b y.down]
  exact Nat.add_le_add (Nat.mul_le_mul_left a hx) (Nat.mul_le_mul_left b hy)

def yes (m : Mass) (j : Nat) : Int := BracketOdds.yes m j
def no (m : Mass) (j : Nat) : Int := BracketOdds.no m j

theorem conditioned (x m : Mass) (j : Nat) (h : below x m) :
    yes x j * no m j ≤ yes m j * no x j := by
  unfold below at h
  unfold yes no BracketOdds.yes BracketOdds.no
  rw [← Int.natCast_mul,← Int.natCast_mul, Nat.mul_mul_mul_comm x.up,
      Nat.mul_mul_mul_comm m.up]
  exact Int.ofNat_le.mpr (Nat.mul_le_mul_right _ h)

abbrev Fee := Int × Int
def risk (a b : Int) (q : Fee) := a*q.2 + b*q.1
def change (a b : Int) (p q : Fee) := risk a b q - risk a b p

/-- The upper-odds endpoint maximises the *normalised* Q15 excess for
    a downward move. No log-rate approximation or constant CABAC range. -/
theorem worst (u v a b : Int) (p q : Fee)
    (odds : u*b ≤ a*v) (zero : q.1 ≤ p.1) (one : p.2 ≤ q.2) :
    change u v p q * (a+b) ≤ change a b p q * (u+v) := by
  have sign := Int.mul_nonneg (show 0≤a*v-u*b by omega)
    (show 0≤(q.2-p.2)+(p.1-q.1) by omega)
  have eq : change a b p q * (u+v) - change u v p q * (a+b) =
      (a*v-u*b)*((q.2-p.2)+(p.1-q.1)) := by
    unfold change risk
    grind
  omega

/-- Offline table construction searches exactly the allowed 0..j rows.
    Highest row wins ties. At runtime both sides only read the table. -/
def scan (cost : Nat → Int) : Nat → Nat
  | 0 => 0
  | j+1 =>
    let k := scan cost j
    if cost k < cost (j+1) then k else j+1

theorem minimum (cost : Nat → Int) (j : Nat) :
    scan cost j ≤ j ∧ ∀ k, k ≤ j → cost (scan cost j) ≤ cost k := by
  induction j with
  | zero => simp [scan]
  | succ j ih =>
    rw [scan]
    split <;> constructor
    · exact Nat.le.step ih.1
    · intro k h
      rcases Nat.eq_or_lt_of_le h with e|e
      · subst k; omega
      · exact ih.2 k (by omega)
    · exact Nat.le_refl _
    · intro k h
      rcases Nat.eq_or_lt_of_le h with e|e
      · subst k; omega
      · have := ih.2 k (by omega)
        omega

def best (fees : Nat → Fee) (m : Mass) (j : Nat) :=
  scan (fun k => risk (yes m j) (no m j) (fees k)) j

/-- For the uncertainty set of odds below the endpoint and including it,
    no alternative downward row can beat this worst-case excess. This
    compares the chosen row under x to any competitor at the endpoint. -/
theorem minimax (fees : Nat → Fee) (x m : Mass) (j k : Nat) (hk : k≤j)
    (hyp : below x m)
    (mono : ∀ i, i≤j → (fees i).1 ≤ (fees j).1 ∧ (fees j).2 ≤ (fees i).2) :
    change (yes x j) (no x j) (fees j) (fees (best fees m j)) * (yes m j+no m j) ≤
    change (yes m j) (no m j) (fees j) (fees k) * (yes x j+no x j) := by
  have opt:=minimum (fun i => risk (yes m j) (no m j) (fees i)) j
  have ord:=mono _ opt.1
  have h:=worst _ _ _ _ _ _ (conditioned x m j hyp) ord.1 ord.2
  have nonneg : 0 ≤ yes x j+no x j := by unfold yes no; omega
  exact Int.le_trans h (Int.mul_le_mul_of_nonneg_right
    (Int.sub_le_sub_right (opt.2 k hk) _) nonneg)

def lookup (fees : Nat → Fee) (m : Mass) (comp : Nat) (ip si : Bool) (j : Nat) :=
  if comp = 0 ∧ mode ip si ≠ 0 ∧ m.up < m.down then best fees m j else j

theorem legal (fees : Nat → Fee) (m : Mass) (comp : Nat) (ip si : Bool)
    (j : Nat) (h : j<512) : lookup fees m comp ip si j < 512 := by
  unfold lookup best
  split
  · exact Nat.lt_of_le_of_lt (minimum _ _).1 h
  · exact h

theorem bypass (fees : Nat → Fee) (m : Mass) (comp : Nat) (ip si : Bool)
    (j : Nat) (h : comp ≠ 0 ∨ si = true ∨ m.down ≤ m.up) :
    lookup fees m comp ip si j = j := by
  unfold lookup mode
  split <;> grind

end TSPred.ModeSelection
