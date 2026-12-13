module
public import TSPred.FixedQuality
@[expose] public section
namespace TSPred.PanelGap

/-- Identifiers A=0, B=1, C=2, D=3, E=4. Diagnostic D rows
    cannot increment either the numerator or the denominator. -/
def member (ra : Bool) (c : Nat) : Bool :=
  if ra then c==0 || c==1 || c==2 else c==1 || c==2 || c==4

def addCurve (ra : Bool) (c : Nat) (v : Rat) (a : Rat × Nat) :=
  if member ra c then (a.1+v,a.2+1) else a

theorem diagnostic (ra : Bool) (v : Rat) (a : Rat × Nat) :
    addCurve ra 3 v a=a := by cases ra <;> rfl

theorem exclusion (ra : Bool) (v : Rat) (a : Rat × Nat)
    (f : Rat × Nat → Rat) : f (addCurve ra 3 v a)=f a := by rw [diagnostic]

/-- Sums over completed sequences, equal weight per sequence.
    ml and mr count remaining sequences. No single-QP ratio is a knot
    of these summary curves. All rates have their native sign. -/
structure Panel where
  sl : Rat
  sr : Rat
  ml : Nat
  mr : Nat

def lb (p : Panel) (missing : Rat) := (p.sl+p.ml*missing)/12
def ra (p : Panel) (missing : Rat) := (p.sr+p.mr*missing)/15
def gap (p : Panel) (l r : Rat) := ra p r-lb p l
def neededSum (p : Panel) (l : Rat) := 15*lb p l-p.sr

theorem pass (p : Panel) (l r : Rat) :
    gap p l r≤0 ↔ (p.mr:Rat)*r≤neededSum p l := by
  unfold gap ra neededSum
  grind

theorem sensitivity (p : Panel) (l r a b : Rat) :
    gap p (l+a) (r+b)-gap p l r = p.mr*b/15-p.ml*a/12 := by
  unfold gap ra lb
  grind

theorem enclosure (p : Panel) (l r u v w z : Rat)
    (ll : u≤l) (lh : l≤v) (rl : w≤r) (rh : r≤z) :
    gap p v w ≤ gap p l r ∧ gap p l r ≤ gap p u z := by
  have zeroL : 0≤(p.ml:Rat):=by exact_mod_cast Nat.zero_le _
  have zeroR : 0≤(p.mr:Rat):=by exact_mod_cast Nat.zero_le _
  have a:=Rat.mul_le_mul_of_nonneg_left ll zeroL
  have b:=Rat.mul_le_mul_of_nonneg_left lh zeroL
  have c:=Rat.mul_le_mul_of_nonneg_left rl zeroR
  have d:=Rat.mul_le_mul_of_nonneg_left rh zeroR
  unfold gap ra lb
  grind

theorem equality (p : Panel) (l : Rat) (h : 0<p.mr) :
    gap p l (neededSum p l / p.mr)=0 := by
  have pos : 0<(p.mr:Rat):=by exact_mod_cast h
  unfold gap ra neededSum
  grind

/-- A strict crossing threshold in the unsampled means cannot decide
    whether the full panels already match without additional evidence. -/
theorem undecided (p : Panel) (l : Rat) (h : 0<p.mr) :
    ∃ a b, gap p l a < 0 ∧ 0 < gap p l b := by
  let shift:=neededSum p l / p.mr
  have a:=sensitivity p l shift 0 (-1)
  have b:=sensitivity p l shift 0 1
  have g : gap p l shift=0:=equality p l h
  have pos : 0<(p.mr:Rat):=by exact_mod_cast h
  exact ⟨shift+(-1),shift+1,by grind,by grind⟩

end TSPred.PanelGap
