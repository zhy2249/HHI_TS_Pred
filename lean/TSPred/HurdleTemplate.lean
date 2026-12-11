module
public import TSPred.LastMagnitude
public import TSPred.DependentSupport

/-! R28. The native template clips a magnitude to min(8 + parity, a).
    Separate occurrence of a positive level and the tail of its magnitude.
    This factorization is a statistical hypothesis, not an assumption about
    the actual CABAC source or a claimed theorem about BD-rate. -/
@[expose] public section
namespace TSPred.HurdleTemplate
open TSPred.DependentSupport

structure Stat where
  n : Nat
  nz : Nat
  excess : Nat
  censored : Nat
deriving Repr,DecidableEq

def add (s : Stat) (a : Nat) : Stat :=
  let v:=clipMagnitude a
  ⟨s.n+1,s.nz+(if v=0 then 0 else 1),s.excess+(v-1),s.censored+(if 8≤v then 1 else 0)⟩

def collect (xs : List Nat) := xs.foldl add ⟨0,0,0,0⟩

theorem native_sum (s : Stat) (xs : List Nat) :
    let t:=xs.foldl add s
    t.nz+t.excess=s.nz+s.excess+(xs.map clipMagnitude).sum := by
  induction xs generalizing s with
  | nil => simp
  | cons a xs ih =>
    simp only [List.foldl_cons, List.map_cons,List.sum_cons,ih,add]
    split <;> omega

/-- For any fixed number of remaining same-parity completions the finite
    geometric tail is exact, including its truncation at the legal upper bound. -/
def evenTail (r : Rat) (n : Nat) := (List.range n |>.map (fun k => r^(2*k))).sum

theorem finite_parity_tail (r : Rat) (n : Nat) :
    (1-r*r)*evenTail r n = 1-r^(2*n) := by
  induction n with
  | zero => simp [evenTail,Rat.sub_self]
  | succ n ih =>
    have recurrence : evenTail r (n+1) = evenTail r n + r^(2*n) := by
      simp [evenTail,List.range_succ,Rat.add_zero]
    rw [recurrence,show 2*(n+1)=2*n+1+1 by omega,Rat.pow_succ r (2*n+1),Rat.pow_succ r (2*n)]
    grind

/-- Positive exact observations have one support success, one magnitude stop
    and v-1 continuations. Zeros only have a support failure. -/
def explicitMass (p r : Rat) (a : Nat) :=
  if a=0 then 1-p else p*(1-r)*r^(a-1)

theorem merged_support_example :
    (collect [0,2]).nz+(collect [0,2]).excess=(collect [1,1]).nz+(collect [1,1]).excess ∧
    (collect [0,2]).nz≠(collect [1,1]).nz := by decide

theorem merged_excess_example :
    (collect [0,2]).excess=(collect [1,2]).excess ∧
    (collect [0,2]).nz≠(collect [1,2]).nz := by decide

/-- Likelihood cross-difference of those equally summed but differently supported
    pairs. Even without censoring the pooled native sum need not be sufficient. -/
theorem distinct_likelihood (p r : Rat) :
    explicitMass p r 0 * explicitMass p r 2 - explicitMass p r 1 ^ 2 = p*(1-r)*(r-p) := by
  simp [explicitMass]
  grind

end TSPred.HurdleTemplate
