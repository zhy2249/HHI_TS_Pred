module
public import TSPred.Supported

@[expose] public section
namespace TSPred.R16.QuantBudget

/-- Second-pass greater-than bins for one regular mapped magnitude. -/
def gt (m : Nat) := min 4 (m / 2)

def first : List Nat → Bool → Nat
  | [], _ => 0
  | m :: ms, seen => passOneBins m ms.isEmpty seen + first ms (seen || m != 0)

def second : List Nat → Nat
  | [] => 0
  | m :: ms => gt m + second ms

/-- Native TS-RDOQ debits for a retained significant CG, conditional on the actual
    winning quantized magnitudes. A group discarded by RDO restores its entry. -/
def estimate : List Nat → Nat → Bool → Nat
  | [], b, _ => b
  | m :: ms, b, seen =>
    if b < 4 then b else
      let used := passOneBins m ms.isEmpty seen + (if 8 ≤ b then gt m else 0)
      estimate ms (b-used) (seen || m != 0)

def estimateGroup (ms : List Nat) (b : Nat) :=
  if ms.all (· == 0) then b else estimate ms b false

private theorem pass_one_live (ms : List Nat) (b : Nat) (seen : Bool) :
    (passOne ms b seen).2 - 3 = b - (first ms seen + 3) := by
  induction ms generalizing b seen with
  | nil => simp [passOne, first]
  | cons m ms ih =>
    simp only [passOne, first]
    split
    · simp; omega
    · simp only [ih]; omega

private theorem pass_two_live (ms : List Nat) (b : Nat) :
    (passTwo ms b).2 - 3 = b - (second ms + 3) := by
  induction ms generalizing b with
  | nil => simp [passTwo, second]
  | cons m ms ih =>
    simp only [passTwo, second, gt]
    split
    · simp; omega
    · simp only [ih]; omega

/-- Above the stopping threshold both normative passes pay their complete charge. -/
theorem native_live (ms : List Nat) (b : Nat) (nonzero : ms.all (· == 0) = false) :
    (groupPlan ms b).2 - 3 = b - (first ms false + second ms + 3) := by
  simp only [groupPlan, nonzero, Bool.false_eq_true, ↓reduceIte, pass_two_live]
  have bound := pass_one_live ms b false
  omega

private theorem estimate_bound (ms : List Nat) (b : Nat) (seen : Bool) :
    estimate ms b seen ≤ b := by
  induction ms generalizing b seen with
  | nil => exact Nat.le_refl _
  | cons m ms ih =>
    simp only [estimate]
    split
    · exact Nat.le_refl _
    · exact Nat.le_trans (ih ..) (Nat.sub_le ..)

/-- Examples show that the two budgets can differ numerically below four. Only
    a final inferred nonzero after all zeros can leave a *usable* difference. -/
private theorem witness (ms : List Nat) (b : Nat) (seen : Bool)
    (diff : estimate ms b seen - 3 ≠ b - (first ms seen + second ms + 3)) :
    ∃ n m, seen = false ∧ ms = List.replicate n 0 ++ [m] ∧ 2 ≤ m ∧ b = n+7 := by
  induction ms generalizing b seen with
  | nil => simp [estimate, first, second] at diff
  | cons m ms ih =>
    simp only [estimate, first, second] at diff
    by_cases low : b < 4
    · simp only [low, ↓reduceIte] at diff
      omega
    simp only [low, ↓reduceIte] at diff
    let f := passOneBins m ms.isEmpty seen
    by_cases pay : 8 ≤ b ∨ gt m = 0
    · have eq : f + (if 8 ≤ b then gt m else 0) = f + gt m := by
        rcases pay with pay|pay <;> simp [pay]
      change estimate ms (b-(f+_)) _ - 3 ≠ b - (_ + _ + 3) at diff
      rw [eq] at diff
      obtain ⟨n,v,hseen,hms,hv,hb⟩ := ih (b-(f+gt m)) (seen || m != 0) (by
        intro h
        apply diff
        rw [h]
        dsimp [f]
        omega)
      have hs : seen = false := by simpa using (Bool.or_eq_false_iff.mp hseen).1
      have hm : m = 0 := by simpa using (Bool.or_eq_false_iff.mp hseen).2
      subst m
      refine ⟨n+1,v,hs,?_,hv,?_⟩
      · simp [List.replicate_succ,hms]
      · have he : ms.isEmpty = false := by simp [hms]
        simp [f,he,passOneBins,gt] at hb
        omega
    · have weak : b < 8 := by omega
      have large : 2 ≤ m := by
        by_cases small : m < 2
        · have z : gt m = 0 := by simp [gt,show m/2=0 by omega]
          exact False.elim (pay (Or.inr z))
        · omega
      simp only [show ¬8 ≤ b by omega, ↓reduceIte, Nat.add_zero] at diff
      cases ms with
      | nil =>
        cases seen with
        | true =>
          simp [estimate, first, second, passOneBins, show m ≠ 0 by omega, show 1 < m by omega] at diff
          omega
        | false =>
          refine ⟨0,m,rfl,rfl,large,?_⟩
          simp [estimate, first, second, passOneBins, show m ≠ 0 by omega, show 1 < m by omega] at diff
          omega
      | cons x xs =>
        have cost : passOneBins m (x::xs).isEmpty seen = 4 := by
          simp [passOneBins, show m ≠ 0 by omega, show 1 < m by omega]
        rw [cost] at diff
        have ub := estimate_bound (x::xs) (b-4) (seen || m != 0)
        omega

/-- Exact numerical budgets are unnecessary in full bypass. At a common group
    entry, any outgoing disagreement with a remaining regular bin opportunity
    requires this single exceptional coefficient shape and entry value. -/
theorem live_shape (ms : List Nat) (b : Nat)
    (diff : estimateGroup ms b - 3 ≠ (groupPlan ms b).2 - 3) :
    ∃ n m, ms = List.replicate n 0 ++ [m] ∧ 2 ≤ m ∧ b = n+7 := by
  cases h : ms.all (· == 0) with
  | true => simp [estimateGroup,groupPlan,h] at diff
  | false =>
    rw [native_live ms b h] at diff
    simp only [estimateGroup,h,Bool.false_eq_true,↓reduceIte] at diff
    obtain ⟨n,m,_,rest⟩ := witness ms b false diff
    exact ⟨n,m,rest⟩

private theorem shape_cost (n m : Nat) (big : 2 ≤ m) :
    first (List.replicate n 0 ++ [m]) false = n+3 ∧
    second (List.replicate n 0 ++ [m]) = gt m ∧
    estimate (List.replicate n 0 ++ [m]) (n+7) false = 4 := by
  induction n with
  | zero =>
    simp [first,second,estimate,passOneBins,show m ≠ 0 by omega,show 1 < m by omega]
  | succ n ih =>
    have h4 : ¬ n + 1 + 7 < 4 := by omega
    have h8 : 8 ≤ n + 1 + 7 := by omega
    simp [List.replicate_succ,first,second,estimate,passOneBins,h4,h8,gt,
      show n + 1 + 7 - 1 = n+7 by omega,ih.1,ih.2.1,ih.2.2]
    omega

theorem shape_exits (n m : Nat) (big : 2 ≤ m) :
    estimateGroup (List.replicate n 0 ++ [m]) (n+7) = 4 ∧
    (groupPlan (List.replicate n 0 ++ [m]) (n+7)).2 < 4 := by
  have member : m ∈ List.replicate n 0 ++ [m] := by simp
  have nz : (List.replicate n 0 ++ [m]).all (· == 0) = false := by
    cases h : (List.replicate n 0 ++ [m]).all (· == 0) with
    | false => rfl
    | true =>
      have bad := List.all_eq_true.mp h m member
      simp at bad
      omega
  obtain ⟨a,c,d⟩ := shape_cost n m big
  refine ⟨by simpa [estimateGroup,nz] using d, ?_⟩
  have h := native_live _ (n+7) nz
  rw [a,c] at h
  have positive : 1 ≤ gt m := by unfold gt; omega
  omega

theorem live_iff (ms : List Nat) (b : Nat) :
    estimateGroup ms b - 3 ≠ (groupPlan ms b).2 - 3 ↔
    ∃ n m, ms = List.replicate n 0 ++ [m] ∧ 2 ≤ m ∧ b = n+7 := by
  refine ⟨live_shape ms b, ?_⟩
  rintro ⟨n,m,rfl,hm,rfl⟩
  obtain ⟨a,c⟩ := shape_exits n m hm
  omega

end TSPred.R16.QuantBudget
