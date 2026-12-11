module
public import TSPred.NativeMagnitudeGate
public import TSPred.ConditionalOdds
@[expose] public section
namespace TSPred.TemporalRank

/-- The previous TS sample has a real unsigned quantized level a. In pure
    bypass that level is also its coded rank. The other path applies the
    native integer permutation with causal predictor p. -/
def syntaxRank (mapped : Bool) (p a : Nat) :=
  if mapped then NativeMagnitudeGate.rank p a else a

def packed (a : Nat) := min 10 a
def high (t a : Nat) : Bool := decide (t ≤ a)

theorem packed_exact {t : Nat} (h : t ≤ 10) (a : Nat) :
    high t (packed a) = high t a := by simp [high, packed, Nat.le_min, h]

theorem significance (mapped : Bool) (p a : Nat) :
    high 1 (syntaxRank mapped p a) = high 1 a := by
  cases mapped <;> grind [syntaxRank, NativeMagnitudeGate.rank, high]

/-- A collocated true level and its coded rank disagree at a regular magnitude
    threshold in precisely two cases. The threshold concerns the previous
    sample. It is independent of the current decoder's remaining-bin budget. -/
theorem disagreement {t : Nat} (h : 2 ≤ t) (mapped : Bool) (p a : Nat) :
    high t (syntaxRank mapped p a) ≠ high t a ↔
      mapped = true ∧ ((a = p ∧ t ≤ p) ∨ (0 < a ∧ a < p ∧ a+1 = t)) := by
  cases mapped <;> grind [syntaxRank, NativeMagnitudeGate.rank, high]

structure Bin where
  /-- Zero is a known TS rank. none means the collocated TS sample is unavailable. -/
  previous : Option (Nat × Nat)
  threshold : Nat
  nativeCost : Nat
  lowCost : Nat
  highCost : Nat

def cost (useRank : Bool) (x : Bin) : Nat :=
  match x.previous with
  | none => x.nativeCost
  | some (a,r) => if high x.threshold (if useRank then r else a) then x.highCost else x.lowCost

def differenceBudget (x : Bin) : Nat :=
  match x.previous with
  | none => 0
  | some (a,r) => if high x.threshold a = high x.threshold r then 0
                    else (x.highCost-x.lowCost)+(x.lowCost-x.highCost)

theorem pointwise (x : Bin) :
    cost true x ≤ cost false x + differenceBudget x ∧
    cost false x ≤ cost true x + differenceBudget x := by
  rcases x with ⟨past,t,n,l,h⟩
  cases past with
  | none => simp [cost,differenceBudget]
  | some pair =>
    obtain ⟨a,r⟩ := pair
    cases ha : high t a <;> cases hr : high t r <;> simp [cost,differenceBudget,ha,hr] <;> omega

theorem price_bound (xs : List Bin) (b : Bool) :
    (xs.map (cost b)).sum ≤ (xs.map (cost (!b))).sum + (xs.map differenceBudget).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have h := pointwise x
    cases b <;> simp_all <;> omega

/-- For a model that only changes the price on known collocated sites, its
    fixed-history fractional saving cannot exceed the entire native price of
    the sites it reaches. This requires no fitted probability assumption. -/
def coveredCost (x : Bin) : Nat := if x.previous.isSome then x.nativeCost else 0

theorem coverage_cap (xs : List Bin) (b : Bool) :
    (xs.map Bin.nativeCost).sum ≤ (xs.map (cost b)).sum + (xs.map coveredCost).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have h : x.nativeCost ≤ cost b x + coveredCost x := by
      rcases x with ⟨past,t,n,l,h⟩
      cases past <;> simp [cost,coveredCost]
    simp only [List.map_cons,List.sum_cons]
    omega

/-- Deterministic finite minimizer of the actual penalized integer price.
    Ties keep the earlier candidate, starting with the unmodified native row. -/
def choose (f : Int → Nat) (start : Int) : List Int → Int
  | [] => start
  | d :: ds => choose f (if f d < f start then d else start) ds

theorem choose_minimizes (f : Int → Nat) (c : Int) (ds : List Int) :
    f (choose f c ds) ≤ f c ∧ ∀ d ∈ ds, f (choose f c ds) ≤ f d := by
  induction ds generalizing c with
  | nil => simp [choose]
  | cons d ds ih =>
    let k := if f d < f c then d else c
    obtain ⟨hk,rest⟩ := ih k
    have hc : f k ≤ f c ∧ f k ≤ f d := by unfold k; split <;> omega
    change f (choose f k ds) ≤ f c ∧ _
    exact ⟨by omega,fun x h => by
      change f (choose f k ds) ≤ f x
      rcases List.mem_cons.mp h with eq|mem
      · subst x; omega
      · exact rest _ mem⟩

theorem independent_pair (f g : Int → Nat) (ds : List Int) {u v : Int} (hu : u∈0::ds) (hv : v∈0::ds) :
    f (choose f 0 ds) + g (choose g 0 ds) ≤ f u + g v := by
  obtain ⟨fa,fb⟩ := choose_minimizes f 0 ds
  obtain ⟨ga,gb⟩ := choose_minimizes g 0 ds
  have left : f (choose f 0 ds) ≤ f u := by rcases List.mem_cons.mp hu with e|h; subst u; exact fa; exact fb _ h
  have right : g (choose g 0 ds) ≤ g v := by rcases List.mem_cons.mp hv with e|h; subst v; exact ga; exact gb _ h
  omega

end TSPred.TemporalRank
