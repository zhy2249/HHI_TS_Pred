module
public import TSPred.QuantBudget

@[expose] public section
namespace TSPred.R16.CertifiedCF2
open QuantBudget

structure Prefix where
  firstLeft : Nat
  greater : Nat
deriving DecidableEq, Repr

def debit (m : Nat) (inferred : Bool) :=
  (if inferred then 0 else 1) + (if m = 0 then 0 else 2 + if 1 < m then 1 else 0)

def accept (p : Prefix) (m : Nat) (inferred : Bool) : Prefix :=
  if p.firstLeft < 4 then p else
    ⟨p.firstLeft - debit m inferred, p.greater + gt m⟩

def correct (p : Prefix) (estimated : Nat) : Bool :=
  decide (estimated < 4 ∧ 4 ≤ p.firstLeft ∧ p.firstLeft < p.greater + 4)

def finish (entry : Nat) (p : Prefix) (retained : Bool) : Nat :=
  if retained then p.firstLeft - p.greater else entry

def prefixState (p : Prefix) : List Nat → Prefix
  | [] => p
  | a :: rest => prefixState (accept p a false) rest

def groupState (p : Prefix) (seen : Bool) : List Nat → Prefix
  | [] => p
  | a :: rest => groupState (accept p a (rest.isEmpty && !seen)) (seen || a != 0) rest

private theorem debit_native (m : Nat) (last seen : Bool) :
    debit m (last && !seen) = passOneBins m last seen := by
  cases last <;> cases seen <;> simp [debit,passOneBins]

/-- A native debit is representable before the C++ signed subtraction. -/
theorem debit_bound (m : Nat) (inferred : Bool) : debit m inferred ≤ 4 := by
  cases inferred <;> simp only [debit,Bool.false_eq_true,↓reduceIte] <;>
    split <;> (try split) <;> omega

theorem accepted_integer (p : Prefix) (a : Nat) (inferred : Bool) (active : 4 ≤ p.firstLeft) :
    ((accept p a inferred).firstLeft : Int) = (p.firstLeft : Int) - (debit a inferred : Int) := by
  have fits := debit_bound a inferred
  simp only [accept,show ¬p.firstLeft < 4 by omega,↓reduceIte]
  omega

theorem group_bounds (ms : List Nat) (p : Prefix) (seen : Bool) :
    (groupState p seen ms).firstLeft ≤ p.firstLeft ∧
    (groupState p seen ms).greater ≤ p.greater + 4*ms.length := by
  induction ms generalizing p seen with
  | nil => simp [groupState]
  | cons a ms ih =>
    let next := accept p a (ms.isEmpty && !seen)
    have left : next.firstLeft ≤ p.firstLeft ∧ next.greater ≤ p.greater + 4 := by
      simp only [next,accept]
      split <;> simp [gt]
      exact Nat.min_le_left ..
    have rest := ih next (seen || a != 0)
    change (groupState next _ ms).firstLeft ≤ _ ∧ (groupState next _ ms).greater ≤ _
    simp only [List.length_cons]
    omega

/-- The tested TS support is at most 32×32. Even charging a whole such TU
    as one group leaves both the sum and the C++ comparison within int32. -/
theorem machine_bounds (ms : List Nat) (b : Nat) (seen : Bool)
    (size : ms.length ≤ 1024) (entry : b ≤ initialBudget 32 32) :
    let q := groupState ⟨b,0⟩ seen ms
    q.firstLeft ≤ 1792 ∧ q.greater + 4 < 2^31 ∧
    -(2^31 : Int) ≤ (q.firstLeft : Int) - (q.greater : Int) ∧
    (q.firstLeft : Int) - (q.greater : Int) < 2^31 := by
  have h := group_bounds ms ⟨b,0⟩ seen
  change b ≤ 1792 at entry
  simp only [Nat.zero_add] at h
  dsimp
  omega

private theorem group_state (ms : List Nat) (p : Prefix) (seen : Bool) :
    (groupState p seen ms).firstLeft = (passOne ms p.firstLeft seen).2 ∧
    (4 ≤ (groupState p seen ms).firstLeft → (groupState p seen ms).greater = p.greater + second ms) := by
  induction ms generalizing p seen with
  | nil => simp [groupState,passOne,second]
  | cons a ms ih =>
    simp only [groupState]
    let next := accept p a (ms.isEmpty && !seen)
    obtain ⟨left,greater⟩ := ih next (seen || a != 0)
    by_cases inactive : p.firstLeft < 4
    · have eq : next = p := by simp [next,accept,inactive]
      rw [eq] at left greater
      have val : (passOne ms p.firstLeft (seen || a != 0)).2 = p.firstLeft := by
        cases ms <;> simp [passOne,inactive]
      have same := left.trans val
      simp [accept,inactive,passOne,same,show ¬4 ≤ p.firstLeft by omega]
    · simp only [passOne,inactive,↓reduceIte]
      have nf : next.firstLeft = p.firstLeft - passOneBins a ms.isEmpty seen := by
        simp [next,accept,inactive,debit_native]
      rw [← nf]
      refine ⟨left,?_⟩
      intro active
      have g := greater active
      have ng : next.greater = p.greater + gt a := by simp [next,accept,inactive]
      rw [ng] at g
      simpa [second,Nat.add_assoc] using g

/-- A retained CG preserves the normative balance whenever four bins remain.
    A rejected trial restores its original entry even if it visited nonzero levels. -/
theorem next_group (ms : List Nat) (b : Nat) :
    finish b (groupState ⟨b,0⟩ false ms) (!(ms.all (· == 0))) - 3 =
      (groupPlan ms b).2 - 3 := by
  cases z : ms.all (· == 0) with
  | true => simp [finish,groupPlan,z]
  | false =>
    obtain ⟨f,g⟩ := group_state ms ⟨b,0⟩ false
    change (groupState ⟨b,0⟩ false ms).firstLeft = (passOne ms b false).2 at f
    simp only [Bool.not_false,finish,↓reduceIte,groupPlan,z,Bool.false_eq_true]
    by_cases active : 4 ≤ (groupState ⟨b,0⟩ false ms).firstLeft
    · have val := g active
      simp only [Nat.zero_add] at val
      rw [val,f,QuantBudget.pass_two_live,Nat.sub_sub]
    · have ub := pass_two_budget ms (passOne ms b false).2
      omega

theorem rollback (b : Nat) (p : Prefix) : finish b p false = b := rfl

private def prefixCharge : List Nat → Nat
  | [] => 0
  | a :: rest => debit a false + prefixCharge rest

private theorem active_prefix (ms : List Nat) (p : Prefix) (active : 4 ≤ (prefixState p ms).firstLeft) :
    p.firstLeft = (prefixState p ms).firstLeft + prefixCharge ms ∧
    (prefixState p ms).greater = p.greater + second ms := by
  induction ms generalizing p with
  | nil => simp [prefixState,prefixCharge,second]
  | cons a ms ih =>
    simp only [prefixState] at *
    obtain ⟨l,g⟩ := ih (accept p a false) active
    by_cases low : p.firstLeft < 4
    · simp [accept,low] at l active
      omega
    · simp only [accept,low,↓reduceIte] at l g active ⊢
      simp only [prefixCharge,second]
      constructor <;> omega

private theorem first_prefix (pre : List Nat) (a : Nat) (tail : List Nat) (b : Nat) (seen : Bool)
    (live : prefixCharge pre + 4 ≤ b) :
    pre.length < (passOne (pre ++ a :: tail) b seen).1 ∧
    (passOne (pre ++ a :: tail) b seen).2 ≤ b - prefixCharge pre := by
  induction pre generalizing b seen with
  | nil =>
    simp only [prefixCharge,List.nil_append,List.length_nil,Nat.zero_add] at *
    have u := pass_one_budget (a::tail) b seen
    constructor
    · simp [passOne,show ¬b<4 by omega]
    · simpa using u
  | cons x xs ih =>
    simp only [prefixCharge] at live
    have enough : ¬b < 4 := by omega
    have cost : passOneBins x (xs++a::tail).isEmpty seen = debit x false := by
      simp [passOneBins,debit]
    have used := ih (b - debit x false) (seen || x != 0) (by omega)
    simp only [List.cons_append,List.length_cons,passOne,enough,↓reduceIte,cost,prefixCharge]
    omega

private theorem second_prefix (pre : List Nat) (a : Nat) (tail : List Nat) (b : Nat) :
    pre.length < (passTwo (pre ++ a :: tail) b).1 ↔ second pre + 4 ≤ b := by
  induction pre generalizing b with
  | nil =>
    simp only [List.nil_append,List.length_nil,second,passTwo]
    split <;> simp <;> omega
  | cons x xs ih =>
    simp only [List.cons_append,List.length_cons,second,passTwo]
    split
    · simp; omega
    · simp only [Nat.add_lt_add_iff_right]
      rw [ih]
      simp only [gt]
      omega

/-- For a significant CG, the exact native cutoff at the current scan position
    is 2 for every completion of the unknown suffix. The sign and current
    magnitude do not enter the decision. An inactive group emits no such site. -/
theorem certified_cut (pre : List Nat) (a : Nat) (tail : List Nat) (b estimated : Nat)
    (enabled : correct (prefixState ⟨b,0⟩ pre) estimated = true)
    (significant : (pre ++ a :: tail).all (· == 0) = false) :
    (groupPlan (pre ++ a :: tail) b).1[pre.length]? = some (2 : Int) := by
  simp only [correct,decide_eq_true_eq] at enabled
  obtain ⟨_,active,limited⟩ := enabled
  obtain ⟨l,g⟩ := active_prefix pre ⟨b,0⟩ active
  simp only [Nat.zero_add] at l g
  obtain ⟨p1,remain⟩ := first_prefix pre a tail b false (by omega)
  have p2 := second_prefix pre a tail (passOne (pre++a::tail) b false).2
  have skip : ¬pre.length < (passTwo (pre++a::tail) (passOne (pre++a::tail) b false).2).1 := by omega
  simp [groupPlan,significant,skip,p1]

end TSPred.R16.CertifiedCF2
