module
public import TSPred.CertifiedCF2

@[expose] public section
namespace TSPred.R16.SuffixCut
open QuantBudget CertifiedCF2

def seen (ms : List Nat) := !(ms.all (· == 0))

theorem seen_cons (a : Nat) (ms : List Nat) : seen (a::ms) = ((a != 0) || seen ms) := by
  cases a <;> simp [seen]

/-- Minimum number of first-pass bins if there are k remaining scan positions,
    including the one being priced, in a significant group. k must be positive. -/
def minimum (k : Nat) (alreadyNonzero : Bool) := k + if alreadyNonzero then 0 else 1

def forcedTwo (p : Prefix) (k : Nat) (alreadyNonzero : Bool) : Bool :=
  decide (4 ≤ p.firstLeft ∧ p.firstLeft < p.greater + 4 + minimum k alreadyNonzero)

private theorem first_split (pre : List Nat) (a : Nat) (tail : List Nat) (old : Bool) :
    first (pre ++ a::tail) old = prefixCharge pre + first (a::tail) (old || seen pre) := by
  induction pre generalizing old with
  | nil => simp [seen,prefixCharge]
  | cons x xs ih =>
    have cost : passOneBins x (xs ++ a::tail).isEmpty old = debit x false := by
      simp [passOneBins,debit]
    simp only [List.cons_append,first,prefixCharge,seen_cons]
    rw [cost,ih]
    simp [first,Nat.add_assoc,Bool.or_assoc]

private theorem first_seen (ms : List Nat) : ms.length ≤ first ms true := by
  induction ms with
  | nil => simp [first]
  | cons a ms ih =>
    simp only [first,passOneBins,Bool.true_or,↓reduceIte,List.length_cons]
    omega

private theorem first_nonzero (ms : List Nat) (sig : ms.all (· == 0) = false) :
    ms.length + 1 ≤ first ms false := by
  induction ms with
  | nil => simp at sig
  | cons a ms ih =>
    cases a with
    | zero =>
      have s : ms.all (· == 0) = false := by simpa using sig
      have ne : ms.isEmpty = false := by cases ms <;> simp_all
      simp [first,passOneBins,ne] at ⊢
      have h := ih s
      omega
    | succ a =>
      have h := first_seen ms
      have cc : 2 ≤ passOneBins (a+1) ms.isEmpty false := by
        simp [passOneBins]; omega
      simp only [first,List.length_cons,Bool.false_or,show ((a+1) != 0) = true by simp]
      omega

private theorem first_zeros (n : Nat) : first (List.replicate n 0) true = n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [List.replicate_succ,first,passOneBins,ih,Nat.add_comm]

private theorem first_last_one (n : Nat) : first (List.replicate n 0 ++ [1]) false = n+2 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [List.replicate_succ,first,passOneBins,ih,Nat.add_comm] <;> omega

/-- On an active prefix the only remaining unknown for CF2 versus CF10 is
    the uncapped total first-pass cost of the suffix, including its last inference. -/
theorem actual_cut (pre : List Nat) (a : Nat) (tail : List Nat) (b : Nat)
    (active : 4 ≤ (prefixState ⟨b,0⟩ pre).firstLeft)
    (sig : (pre ++ a::tail).all (· == 0) = false) :
    (groupPlan (pre ++ a::tail) b).1[pre.length]? =
    some (if (prefixState ⟨b,0⟩ pre).greater + 4 + first (a::tail) (seen pre) ≤
             (prefixState ⟨b,0⟩ pre).firstLeft then (10 : Int) else 2) := by
  obtain ⟨f,g⟩ := active_prefix pre ⟨b,0⟩ active
  change b = (prefixState ⟨b,0⟩ pre).firstLeft + prefixCharge pre at f
  change (prefixState ⟨b,0⟩ pre).greater = 0 + second pre at g
  simp only [Nat.zero_add] at g
  have live := (first_prefix pre a tail b false (by omega)).1
  have paid := pass_one_live (pre ++ a::tail) b false
  rw [first_split] at paid
  simp only [Bool.false_or] at paid
  have p2 := second_prefix pre a tail (passOne (pre ++ a::tail) b false).2
  by_cases h : (prefixState ⟨b,0⟩ pre).greater + 4 + first (a::tail) (seen pre) ≤
      (prefixState ⟨b,0⟩ pre).firstLeft
  · have enough := p2.mpr (by omega)
    simp [groupPlan,sig,enough,h]
  · have short : ¬pre.length < (passTwo (pre ++ a::tail) (passOne (pre ++ a::tail) b false).2).1 := by
      rw [p2]; omega
    simp [groupPlan,sig,short,live,h]

private theorem suffix_bound (pre : List Nat) (a : Nat) (tail : List Nat)
    (sig : (pre ++ a::tail).all (· == 0) = false) :
    minimum (tail.length+1) (seen pre) ≤ first (a::tail) (seen pre) := by
  cases e : pre.all (· == 0) with
  | false => simpa [seen,e,minimum] using first_seen (a::tail)
  | true =>
    have h : (a::tail).all (· == 0) = false := by simpa [List.all_append,e] using sig
    simpa [seen,e,minimum] using first_nonzero (a::tail) h

theorem certified (pre : List Nat) (a : Nat) (tail : List Nat) (b : Nat)
    (on : forcedTwo (prefixState ⟨b,0⟩ pre) (tail.length+1) (seen pre) = true)
    (sig : (pre ++ a::tail).all (· == 0) = false) :
    (groupPlan (pre ++ a::tail) b).1[pre.length]? = some (2 : Int) := by
  simp only [forcedTwo,decide_eq_true_eq] at on
  rw [actual_cut pre a tail b on.1 sig]
  have h := suffix_bound pre a tail sig
  split <;> (first | rfl | omega)

/-- The lower bound can be attained by zero suffix coefficients after a
    preceding nonzero, or by a single inferred unit at the end. -/
theorem attainable (pre : List Nat) (n : Nat) :
    ∃ a tail, tail.length = n ∧ (pre ++ a::tail).all (· == 0) = false ∧
      first (a::tail) (seen pre) = minimum (n+1) (seen pre) := by
  cases hz : pre.all (· == 0) with
  | false =>
    refine ⟨0,List.replicate n 0,by simp,by simp [hz],?_⟩
    simpa [seen,hz,minimum,List.replicate_succ] using first_zeros (n+1)
  | true =>
    cases n with
    | zero => exact ⟨1,[],rfl,by simp,by simp [seen,hz,first,passOneBins,minimum]⟩
    | succ n =>
      refine ⟨0,List.replicate n 0 ++ [1],by simp,by simp,?_⟩
      simpa [seen,hz,minimum,List.replicate_succ,Nat.add_assoc] using first_last_one (n+1)

/-- Necessary and sufficient using only the prefix, group length and entry
    budget, conditioned solely on the group being significant. -/
theorem forced_iff (pre : List Nat) (n b : Nat) (active : 4 ≤ (prefixState ⟨b,0⟩ pre).firstLeft) :
    forcedTwo (prefixState ⟨b,0⟩ pre) (n+1) (seen pre) = true ↔
    ∀ a tail, tail.length = n → (pre ++ a::tail).all (· == 0) = false →
      (groupPlan (pre ++ a::tail) b).1[pre.length]? = some (2 : Int) := by
  constructor
  · intro on a tail ht hs
    exact certified pre a tail b (ht ▸ on) hs
  · intro all
    obtain ⟨a,tail,ht,hs,least⟩ := attainable pre n
    have h := all a tail ht hs
    rw [actual_cut pre a tail b active hs,least] at h
    simp only [forcedTwo,decide_eq_true_eq]
    refine ⟨active,?_⟩
    split at h <;> (first | contradiction | omega)

end TSPred.R16.SuffixCut
