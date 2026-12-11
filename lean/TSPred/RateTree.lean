module
public import Std
@[expose] public section
namespace TSPred.RateTree

/-- leafCost is the best actual cost with a common signalled parameter over
    this whole interval, including its leaf marker; splitCost includes its flag. -/
inductive Domain where
  | atom (leafCost : Int)
  | branch (leafCost splitCost : Int) (l r : Domain)
deriving Repr

inductive Choice where | leaf | split (l r : Choice)
deriving Repr,DecidableEq

def opt : Domain → Int
  | .atom c => c
  | .branch c flag l r => min c (flag+opt l+opt r)

def pick : Domain → Choice
  | .atom _ => .leaf
  | .branch c flag l r => if flag+opt l+opt r < c then .split (pick l) (pick r) else .leaf

def cost : Domain → Choice → Option Int
  | .atom c,.leaf => some c
  | .atom _,.split _ _ => none
  | .branch c _ _ _,.leaf => some c
  | .branch _ flag l r,.split a b => do return flag+(←cost l a)+(←cost r b)

theorem attained (d : Domain) : cost d (pick d) = some (opt d) := by
  induction d with
  | atom => rfl
  | branch c flag l r hl hr =>
    by_cases h : flag+opt l+opt r<c
    · simp [pick,h,cost,hl,hr,opt,Int.min_eq_right (Int.le_of_lt h)]
    · simp [pick,h,cost,opt,Int.min_eq_left (by omega : c ≤ flag+opt l+opt r)]

theorem best_valid (d : Domain) (p : Choice) (score : Int) (valid : cost d p=some score) :
    opt d ≤ score := by
  induction d generalizing p score with
  | atom c => cases p <;> simp_all [cost,opt]
  | branch c f l r il ir =>
    cases p with
    | leaf => simp [cost] at valid;unfold opt;omega
    | split a b =>
      cases hl : cost l a with
      | none => simp [cost,hl] at valid
      | some x =>
        cases hr : cost r b with
        | none => simp [cost,hl,hr] at valid
        | some y =>
          have lx:=il a x hl
          have ry:=ir b y hr
          simp [cost,hl,hr] at valid
          unfold opt;omega

end TSPred.RateTree
