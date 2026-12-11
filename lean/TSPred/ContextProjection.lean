module
public import TSPred.NativePartition
@[expose] public section
namespace TSPred.ContextProjection
open TSPred.NativePartition
abbrev Bank := Nat → Model
def put (c : Bank) (id : Nat) (b : Bool) : Bank := fun j=>if j=id then step (c j) b else c j
def agree (s : List Nat) (a b : Bank) := ∀ j∈s,a j=b j
theorem updated (s : List Nat) (a b : Bank) (same : agree s a b) (id : Nat) (v : Bool) :
    agree s (put a id v) (put b id v) := by
  intro j mem
  by_cases h:j=id <;> simp [put,h,same j mem] <;> subst j <;> simp [same id mem]

def price (charge : Model→Bool→Nat) (c : Bank) : List (Nat×Bool) → Nat
  | []=>0
  | x::xs=>charge (c x.1) x.2 + price charge (put c x.1 x.2) xs

theorem identical (charge : Model→Bool→Nat) (s : List Nat) (a b : Bank) (bins : List (Nat×Bool))
    (same : agree s a b) (reach : ∀ x∈bins,x.1∈s) : price charge a bins=price charge b bins := by
  induction bins generalizing a b with
  | nil=>rfl
  | cons x xs ih=>
    simp only [price,same x.1 (reach x (by simp))]
    rw [ih _ _ (updated s a b same x.1 x.2) (fun y hy=>reach y (by simp [hy]))]

def sameSlice (tab : Nat→Int) (g : Nat) := (List.range 4).all (fun p=>tab (g+4*p)==tab g)
theorem skip_pair (tab : Nat→Int) {g p : Nat} (valid:p<4) (ok:sameSlice tab g=true) :
    tab (g+4*p)=tab g := by
  unfold sameSlice at ok
  exact beq_iff_eq.mp (List.all_eq_true.mp ok p (List.mem_range.mpr valid))
end TSPred.ContextProjection
