module
public import Std
@[expose] public section
namespace TSPred.SignMargin

/-- Original cost words contain a pattern index in the low 8 bits. Each side
    of the prefix contains at least one sign completion. -/
def conf (a b : Nat) := 16*(max a b-min a b)/(a+b+2)

theorem symmetric (a b : Nat) : conf a b=conf b a := by
  simp only [conf,Nat.max_comm a b,Nat.min_comm a b,Nat.add_comm a b]

theorem bounded (a b : Nat) : conf a b<16 := by
  unfold conf
  rw [Nat.div_lt_iff_lt_mul (by omega)];omega

/-- Odds against the best pattern under the common-scale model depend on the
    gap normalized by the sum, up to the common positive scale. -/
theorem ratio (lo hi : Nat) (ordered : lo≤hi) :
    (hi+lo+2+(hi-lo))*(lo+1)=(hi+lo+2-(hi-lo))*(hi+1) := by
  have a : hi+lo+2+(hi-lo)=2*(hi+1) := by omega
  have b : hi+lo+2-(hi-lo)=2*(lo+1) := by omega
  rw [a,b];simp [Nat.mul_comm,Nat.mul_left_comm]

/-- Discrete dynamic programming for nonincreasing probability rows. The
    bound is an explicit cap on the next row, and cost is in native bits/32768. -/
def low (a : Nat) (xs : List Nat) := xs.foldl min a
theorem lower (a : Nat) (xs : List Nat) : low a xs≤a ∧ ∀ x∈xs, low a xs≤x := by
  induction xs generalizing a with
  | nil => simp [low]
  | cons b xs ih =>
    have h:=ih (min a b)
    change low (min a b) xs≤a ∧ ∀ x∈b::xs, low (min a b) xs≤x
    exact ⟨by omega,fun x p=>by rcases List.mem_cons.mp p with rfl|p;omega;exact h.2 _ p⟩

def opt (prices : List (Nat→Nat)) (cap : Nat) : Nat :=
  match prices with
  | [] => 0
  | p::tail =>
    let val:= fun j => p j+opt tail j
    low (val 0) ((List.range cap).map fun j=>val (j+1))
termination_by prices.length

inductive Ordered : Nat → List Nat → Prop where
  | nil (cap) : Ordered cap []
  | cons {cap j tail} : j≤cap → Ordered j tail → Ordered cap (j::tail)

def total : List (Nat→Nat) → List Nat → Nat
  | p::ps,j::js => p j+total ps js
  | _,_=>0

theorem optimal (ps : List (Nat→Nat)) (js : List Nat) (cap : Nat)
    (leg : Ordered cap js) (lengths : ps.length=js.length) : opt ps cap≤total ps js := by
  induction leg generalizing ps with
  | nil => cases ps <;> simp_all [opt,total]
  | @cons cap j tail h _ ih =>
    cases ps with
    | nil => simp at lengths
    | cons p ps =>
      simp only [List.length_cons,Nat.add_right_cancel_iff] at lengths
      have sub:=ih ps lengths
      let v:=fun k=>p k+opt ps k
      have choices:=lower (v 0) ((List.range cap).map fun k=>v (k+1))
      have chosen : low (v 0) ((List.range cap).map fun k=>v (k+1))≤v j := by
        cases j with
        | zero => exact choices.1
        | succ j => exact choices.2 _ (List.mem_map.mpr ⟨j,List.mem_range.mpr (by omega),rfl⟩)
      rw [opt,total];exact Nat.le_trans chosen (Nat.add_le_add_left sub _)

end TSPred.SignMargin
