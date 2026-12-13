module
public import TSPred.RootSupport
public import TSPred.CausalGate
@[expose] public section
namespace TSPred.ConditionalSupport

/-- Conditional on the earlier components, x counts silence of this
    component and r counts the cases with current AND
    remaining components silent. Set r=0 when a hit is not required.
    The retained support probability is (d-x)/(d-r). -/
def hit (x d : Nat) := d-x
def miss (x r : Nat) := x-r

theorem partition (r x d : Nat) (a : r≤x) (b : x≤d) :
    hit x d + miss x r = d-r := by unfold hit miss; omega

/-- Two exchangeable independent equal halves, after the same prefix
    conditioning. The active-root event is imposed on the joined area. -/
theorem double (r x d : Nat) (a : r≤x) (b : x≤d) :
    hit x d * miss (x*x) (r*r) ≤ hit (x*x) (d*d) * miss x r := by
  unfold hit miss
  rw [TSSelection.doubleDifference r x a, TSSelection.doubleDifference x d b]
  rw [← Nat.mul_assoc, Nat.mul_right_comm (d-x) (d+x) (x-r)]
  exact Nat.mul_le_mul_left _ (by omega)

theorem sharp (r x d : Nat) (a : r≤x) (b : x≤d) :
    hit (x*x) (d*d) * miss x r - hit x d * miss (x*x) (r*r) =
      (d-x)*(x-r)*(d-r) := by
  unfold hit miss
  rw [TSSelection.doubleDifference r x a, TSSelection.doubleDifference x d b]
  rw [Nat.mul_right_comm (d-x) (d+x) (x-r),← Nat.mul_assoc (d-x) (x-r) (x+r),
      ← Nat.mul_sub,show d+x-(x+r)=d-r by omega]

/-- Increasing absolute odds need not imply increasing residual odds.
    Take d=4,x=3,r=0 and native odds 1/3 and 1. -/
theorem residualCounterexample :
    hit 3 4 * 3 * miss 9 0 > hit 9 16 * miss 3 0 := by decide

/-- Descending log area makes the existing nonincreasing isotonic
    certificate usable. Each of the ten component and mode slots has
    eleven cells, one slot is unreachable because Y is inferred. -/
def key (f k : Nat) := 5*f+k-1
def cell (lw lh : Nat) := 10-(lw+lh)
def index (f k lw lh : Nat) := key f k * 11 + cell lw lh

theorem range (f k lw lh : Nat) (hf : f≤1) (hk : 1≤k ∧ k≤5) :
    key f k<10 ∧ index f k lw lh<110 := by unfold index key cell; omega

theorem injective (f k g z : Nat) (a : 1≤k ∧ k≤5) (b : 1≤z ∧ z≤5) :
    key f k=key g z ↔ f=g ∧ k=z := by unfold key; omega

theorem shape (a b c d : Nat) (h : a+b≤c+d) : cell c d ≤ cell a b := by
  unfold cell
  omega

def step (mant : Nat → Nat) (price : Nat → Nat → Nat) (s : Int) (j q y : Nat) : Nat × Int :=
  (CausalGate.forecast mant s j q, CausalGate.advance s (price j y) (price q y))

theorem nextBounds (mant : Nat → Nat) (price : Nat → Nat → Nat) (s : Int) (j q y : Nat)
    (a : j<512) (b : q<512) :
    (step mant price s j q y).1 < 512 ∧ -(2^63) ≤ (step mant price s j q y).2 ∧
    (step mant price s j q y).2 < 2^63 :=
  ⟨CausalGate.valid mant s j q a b,CausalGate.saturated _ _ _⟩

theorem beforeSymbol (mant : Nat → Nat) (price : Nat → Nat → Nat) (s : Int) (j q y z : Nat) :
    (step mant price s j q y).1 = (step mant price s j q z).1 := rfl

end TSPred.ConditionalSupport
