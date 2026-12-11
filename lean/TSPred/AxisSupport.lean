module
public import TSPred.ConditionalOdds
@[expose] public section
namespace TSPred.AxisSupport

def add (bits pos : Nat) := bits ||| 2^pos
def category (bits pos : Nat) :=
  if bits >>> pos = 0 then 0 else if bits.testBit pos then 2 else 1

structure Axis where
  x : Nat
  y : Nat
deriving Repr,DecidableEq,Inhabited
def empty : Axis := ⟨0,0⟩
def mark (a : Axis) (x y : Nat) := Axis.mk (add a.x x) (add a.y y)
def cell (a : Axis) (x y : Nat) := category a.x x + 3 * category a.y y

theorem mask (bits pos i : Nat) : (add bits pos).testBit i = (bits.testBit i || decide (pos=i)) := by
  simp [add,Nat.testBit_two_pow]

theorem beyond (bits pos : Nat) : category bits pos=0 ↔ bits<2^pos := by
  unfold category
  rw [Nat.shiftRight_eq_div_pow]
  by_cases h : bits<2^pos
  · simp [Nat.div_eq_of_lt h,h]
  · have nz : bits/2^pos ≠ 0 := by
      have := (Nat.le_div_iff_mul_le (Nat.two_pow_pos pos)).mpr (by simpa using Nat.le_of_not_gt h : 1*2^pos≤bits)
      omega
    simp only [nz,↓reduceIte,h,iff_false]
    split <;> decide

theorem exact (bits pos : Nat) : category bits pos=2 ↔ bits.testBit pos=true := by
  unfold category
  by_cases h : bits >>> pos = 0
  · have small : bits<2^pos := (Nat.div_eq_zero_iff_lt (Nat.two_pow_pos _)).mp (by simpa [Nat.shiftRight_eq_div_pow] using h)
    simp [h,Nat.testBit_lt_two_pow small]
  · simp [h]

theorem cell_bound (a : Axis) (x y : Nat) : cell a x y<9 := by
  have small (b i : Nat) : category b i≤2 := by unfold category;split <;> first | omega | split <;> omega
  have := small a.x x;have := small a.y y;unfold cell;omega

/-- Exact support of a separable integer amplitude table. Two earlier
    witnesses can determine that the crossed coefficient is nonzero. -/
theorem crossing (u v : Nat → Nat) (x y i j : Nat)
    (row : 0<u x*v j) (column : 0<u i*v y) : 0<u x*v y := by
  exact Nat.mul_pos (Nat.pos_of_mul_pos_right row) (Nat.pos_of_mul_pos_left column)

/-- Threshold 2 does not inherit the same deterministic implication. -/
theorem threshold_counterexample : 2≤1*2 ∧ 2≤2*1 ∧ ¬2≤1*1 := by decide

/-- A rectangle support cutoff gives coordinate lower bounds from every
    observed positive and from the maxima of any two positives. -/
theorem envelope (x y i j u v : Nat) (a:x≤u ∧ y≤v) (b:i≤u ∧ j≤v) :
    max x i≤u ∧ max y j≤v := by omega

/-- Event history contains only coordinates already decoded at this threshold. -/
def history : List (Nat×Nat) → Axis
  | [] => empty
  | (x,y)::rest => mark (history rest) x y

theorem history_x (xs : List (Nat×Nat)) (i : Nat) :
    (history xs).x.testBit i = xs.any (fun p => decide (p.1=i)) := by
  induction xs with
  | nil => simp [history,empty]
  | cons p _ ih => rcases p with ⟨x,y⟩;simp [history,mark,mask,ih,Bool.or_comm]
theorem history_y (xs : List (Nat×Nat)) (i : Nat) :
    (history xs).y.testBit i = xs.any (fun p => decide (p.2=i)) := by
  induction xs with
  | nil => simp [history,empty]
  | cons p _ ih => rcases p with ⟨x,y⟩;simp [history,mark,mask,ih,Bool.or_comm]

end TSPred.AxisSupport
