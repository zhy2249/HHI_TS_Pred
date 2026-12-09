module
public import TSPred.Lattice

@[expose] public section
namespace TSPred.R18.Line

/-- One site of a row (or its transposed column). The orthogonal parent
    and the following row are fixed. Boundary children have magnitude 0. -/
structure Site where
  term : Term
  base : Nat
  fixed : Nat
  child : Child

def fee (s : Site) (prev : Nat) (m : Move) : Int :=
  let b := level s.base m
  cost s.term b (max prev s.fixed) + s.child.price b

/-- Before/after difference of a neighbouring pair. All terms outside
    their shared child factor are unary in this two-variable problem. -/
def pair (left right : Nat → Int) (c : Child) (a b : Nat) : Int :=
  left a + right b + cost c.term b (max a c.other)

theorem interaction (l r : Nat → Int) (c : Child) (a b b' : Nat) (m : Move) :
    let a' := level a m
    pair l r c a' b' - pair l r c a b =
      (pair l r c a' b - pair l r c a b) + (pair l r c a b' - pair l r c a b) +
      ({c with magnitude:=b'}.adjustment a m - {c with magnitude:=b}.adjustment a m) := by
  dsimp only [pair]
  rw [adjustment_exact,adjustment_exact]
  simp only [Child.price]
  omega

structure Result where
  score : Int
  path : List Move

/-- Evaluate the continuation once for each level (at most three states).
    A shared table prevents exponential reevaluation of the suffix. -/
structure Three where
  same : Result
  lower : Result
  higher : Result

def cells (f : Move → Result) : Three := ⟨f .keep,f .lower,f .raise⟩
def cell (t : Three) : Move → Result
  | .keep => t.same
  | .lower => t.lower
  | .raise => t.higher

@[simp] theorem cell_of (f : Move → Result) (m : Move) : cell (cells f) m = f m := by
  cases m <;> rfl

/-- When costs tie, prefer the smaller magnitude as in the screening DP.
    At 0, 1 or 32767 some nominal options duplicate the current level. -/
def ascending : Move → Move
  | .keep => .lower
  | .lower => .keep
  | .raise => .raise

def best (j : Move → Int) := ascending (firstMinimum (j ∘ ascending))

theorem best_le (j : Move → Int) (m : Move) : j (best j) ≤ j m := by
  have inv : ascending (ascending m) = m := by cases m <;> rfl
  simpa only [best,Function.comp_apply,inv] using minimum (j ∘ ascending) (ascending m)

def extend (s : Site) (t : Three) (prev : Nat) : Result :=
  let j := fun m => fee s prev m + (cell t m).score
  let m := best j
  ⟨j m,m :: (cell t m).path⟩

inductive Plan where
  | stop
  | stage (s : Site) (t : Three)

def run : Plan → Nat → Result
  | .stop, _ => ⟨0,[]⟩
  | .stage s t, prev => extend s t prev

/-- Return a data constructor, not a partially applied function. This keeps
    the compiler from rebuilding the suffix for every incoming state. -/
def compileLine : List Site → Plan
  | [] => .stop
  | s::ss =>
    let tail := compileLine ss
    .stage s (cells (fun m => run tail (level s.base m)))

def solve (ss : List Site) (prev : Nat) := run (compileLine ss) prev

theorem solve_cons (s : Site) (ss : List Site) (prev : Nat) :
    solve (s::ss) prev = extend s (cells (fun m => solve ss (level s.base m))) prev := rfl

def pathCost : List Site → Nat → List Move → Int
  | s::ss, prev, m::ms => fee s prev m + pathCost ss (level s.base m) ms
  | _, _, _ => 0

theorem attained (ss : List Site) (prev : Nat) :
    (solve ss prev).path.length = ss.length ∧
    (solve ss prev).score = pathCost ss prev (solve ss prev).path := by
  induction ss generalizing prev with
  | nil => simp [solve,compileLine,run,pathCost]
  | cons s ss ih =>
    simp only [solve_cons,extend,cell_of,List.length_cons,pathCost]
    exact ⟨congrArg Nat.succ (ih _).1,congrArg (fun x => fee _ _ _ + x) (ih _).2⟩

theorem optimal (ss : List Site) (prev : Nat) (ms : List Move) (valid : ms.length = ss.length) :
    (solve ss prev).score ≤ pathCost ss prev ms := by
  induction ss generalizing ms prev with
  | nil => simp [solve,compileLine,run,pathCost]
  | cons s ss ih =>
    cases ms with
    | nil => simp at valid
    | cons m ms =>
      have opt := ih (level s.base m) ms (by simpa using valid)
      let j := fun v => fee s prev v + (solve ss (level s.base v)).score
      have h := best_le j m
      simp only [solve_cons,extend,cell_of,pathCost]
      exact le_trans h (Int.add_le_add_left opt _)

end TSPred.R18.Line
