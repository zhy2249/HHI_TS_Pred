module
public import Std

/-! R23. A nonempty coefficient group, or a nonempty TU of coefficient groups.
    The native path infers the last indicator when all earlier indicators were zero.
    ps contains the probabilities of ONE on the successive all-zero prefix, in
    integer units of d. Alpha is the virtual last-position ONE probability. -/
@[expose] public section
namespace TSPred.NonemptySupport

def survival (d : Nat) : List Nat → Nat
  | [] => 1
  | p::ps => (d-p)*survival d ps

def mass (d alpha : Nat) : List Nat → Nat
  | [] => alpha
  | p::ps => p * d^(ps.length+1) + (d-p)*mass d alpha ps

/-- The first-hit categories are a disjoint partition. Conditioning removes
    exactly the virtual all-zero mass and renormalizes every other category. -/
theorem total_mass {d alpha : Nat} (last : alpha ≤ d) (ps : List Nat) (valid : ∀ p ∈ ps, p ≤ d) :
    mass d alpha ps + (d-alpha)*survival d ps = d^(ps.length+1) := by
  induction ps with
  | nil => simp [mass,survival]; omega
  | cons p ps ih =>
    have hp := valid p (by simp)
    have tail := ih (fun a h => valid a (by simp [h]))
    simp only [mass,survival,List.length_cons]
    calc
      _ = p*d^(ps.length+1)+(d-p)*(mass d alpha ps+(d-alpha)*survival d ps) := by
        simp only [Nat.mul_add]; ac_rfl
      _ = (p+(d-p))*d^(ps.length+1) := by rw [tail,Nat.add_mul]
      _ = _ := by rw [show p+(d-p)=d by omega, Nat.pow_succ d (ps.length+1), Nat.mul_comm]

def hitWeight (d : Nat) : List Nat → Nat → Nat
  | [], _ => 1
  | p::ps, 0 => p*d^ps.length
  | p::ps, i+1 => (d-p)*hitWeight d ps i

def keptWeight (d alpha : Nat) : List Nat → Nat → Nat
  | [], _ => alpha
  | p::ps, 0 => p*d^(ps.length+1)
  | p::ps, i+1 => (d-p)*keptWeight d alpha ps i

/-- Among paths which hit before the inferred last position the relative odds
    are unchanged. Only the last-only category receives a different multiplier. -/
theorem tilt (d alpha : Nat) (ps : List Nat) (i : Nat) (valid : i ≤ ps.length) :
    keptWeight d alpha ps i = (if i=ps.length then alpha else d)*hitWeight d ps i := by
  induction ps generalizing i with
  | nil =>
    have eq : i=0 := by simpa using valid
    simp [eq,keptWeight,hitWeight]
  | cons p ps ih =>
    cases i with
    | zero => simp [keptWeight,hitWeight,Nat.pow_succ,Nat.mul_left_comm,Nat.mul_comm]
    | succ i =>
      have h : i ≤ ps.length := by simpa using valid
      simp only [keptWeight,hitWeight,List.length_cons,Nat.succ.injEq,ih i h]
      ac_rfl

def scale := 32768
def representative (index : Nat) := 64*index+32

def exclude (d : Nat) (ps : List Nat) (alpha : Nat) : Nat :=
  ps.foldr (fun p tail => (d-p)*tail/d) (d-alpha)

theorem exclude_le (d alpha : Nat) (ps : List Nat) : exclude d ps alpha ≤ d := by
  induction ps with
  | nil => simp [exclude]
  | cons p ps ih =>
    change ((d-p)*exclude d ps alpha)/d ≤ d
    exact Nat.div_le_of_le_mul (Nat.le_trans (Nat.mul_le_mul_left _ ih)
      (Nat.mul_le_mul_right d (Nat.sub_le d p)))

theorem exclude_head (d alpha p : Nat) (ps : List Nat) : exclude d (p::ps) alpha ≤ d-p := by
  change (d-p)*exclude d ps alpha/d ≤ d-p
  exact Nat.div_le_of_le_mul (by simpa [Nat.mul_comm] using Nat.mul_le_mul_left (d-p) (exclude_le d alpha ps))

def adjusted (d p e : Nat) := min (d-1) ((p*d+(d-e)/2)/(d-e))

theorem legal_state (d p e : Nat) (pos : 0 < p) (inside : p < d) (support : e ≤ d-p) :
    p ≤ adjusted d p e ∧ adjusted d p e < d := by
  have den : 0 < d-e := by omega
  have mul := Nat.mul_le_mul_left p (Nat.sub_le d e)
  have lower : p ≤ (p*d+(d-e)/2)/(d-e) :=
    (Nat.le_div_iff_mul_le den).mpr (by omega)
  unfold adjusted
  omega

theorem pass_one_reaches_last {n b : Nat} (nPos : 0 < n) :
    (∀ i, i < n → 4 ≤ b-i) ↔ n+3 ≤ b := by
  constructor
  · intro all
    have := all (n-1) (by omega)
    omega
  · intro enough i hi; omega

/-- The probability used for the arithmetic split never enters the semantic
    update of the native context. This holds for any sequence of original bins. -/
def process (update : S → Bool → S) (partition : S → Nat) (s : S) :
    List Bool → List Nat × S
  | [] => ([],s)
  | b::tail =>
    let next := process update partition (update s b) tail
    (partition s :: next.1,next.2)

theorem same_native_state (update : S → Bool → S) (a b : S → Nat) (s : S) (trace : List Bool) :
    (process update a s trace).2 = (process update b s trace).2 := by
  induction trace generalizing s with
  | nil => rfl
  | cons bit xs ih => exact ih (update s bit)

end TSPred.NonemptySupport
