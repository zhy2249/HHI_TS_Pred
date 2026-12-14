module
public import TSPred.BorderRegret
public import TSPred.CausalGate
@[expose] public section
namespace TSPred.BorderMix

/-- The control is either R136 or its R141 minimax compromise.
    The other prediction is R139. Scores reset at picture start.
    Only k=1 and k=2 with forced transitions participate. -/
structure State where
  one : Int := 0
  two : Int := 0
  deriving Inhabited

def separate (split : Bool) (k : Nat) := split && k==2
def get (s : State) (split : Bool) (k : Nat) :=
  if separate split k then s.two else s.one
def step (s : State) (split : Bool) (k : Nat) (p q : Nat) :=
  if separate split k then {s with two:=CausalGate.advance s.two p q}
  else {s with one:=CausalGate.advance s.one p q}

def forecast (s : State) (split : Bool) (k : Nat) (t : Nat→Nat) (p q : Nat) :=
  CausalGate.forecast t (get s split k) p q

theorem legal (s : State) (split : Bool) (k : Nat) (t : Nat→Nat) (p q : Nat)
    (hp : p<512) (hq : q<512) : forecast s split k t p q<512 := CausalGate.valid _ _ _ _ hp hq

theorem localUpdate (s : State) (split : Bool) (k p q : Nat) :
    get (step s split k p q) split k=CausalGate.advance (get s split k) p q := by
  simp only [step,get]
  split <;> rfl

theorem independent (s : State) (k p q : Nat) :
    get (step s true 1 p q) true 2=s.two ∧ get (step s true 2 p q) true 1=s.one ∧
    (step s false k p q).two=s.two := by simp [step,separate,get]

/-- On realized Q15 costs the exact decomposition of gating error
    uses the better whole-segment expert as comparator. The gap
    can have either sign. No real-valued mixture guarantee assumed. -/
def excess (p q chosen : Int) := chosen-min p q
theorem identity (p q chosen : Int) :
    chosen-p = excess p q chosen-max 0 (p-q) := by unfold excess;omega

theorem relative (p q chosen : Int) :
    chosen-q = excess p q chosen-max 0 (q-p) := by unfold excess;omega

/-- Splitting by k cannot hurt the segment oracle. It can increase
    actual cost exactly when the increase in realized excess exceeds
    the reduction in the oracle price. -/
theorem refinement (a b c d x y z : Int) :
    0≤min (a+c) (b+d)-(min a b+min c d) ∧
    (x+y < z ↔
      excess a b x + excess c d y - excess (a+c) (b+d) z < min (a+c) (b+d)-(min a b+min c d)) := by
  unfold excess
  omega

end TSPred.BorderMix
