module
public import TSPred.SignMargin
@[expose] public section
namespace TSPred.ReducedSignCost

def representative (table : Nat→Int) : Nat→Nat
  | 0 => 0
  | i+1 => if table (i+1)=table i then representative table i else i+1

theorem same_price (t : Nat→Int) (i : Nat) : t (representative t i)=t i := by
  induction i with
  | zero=>rfl
  | succ i ih=>unfold representative;split <;> simp_all

theorem within (t : Nat→Int) (i : Nat) : representative t i≤i := by
  induction i with
  | zero=>simp [representative]
  | succ i ih=>unfold representative;split <;> omega

theorem threshold (a b t : Nat) :
    t≤SignMargin.conf a b ↔ t*(a+b+2)≤16*(max a b-min a b) := by
  unfold SignMargin.conf
  exact Nat.le_div_iff_mul_le (by omega)

theorem ordered_threshold (lo hi t : Nat) (sorted : lo≤hi) :
    t≤SignMargin.conf lo hi ↔ t*(hi+lo+2)≤16*(hi-lo) := by
  simpa [Nat.max_eq_right sorted,Nat.min_eq_left sorted,Nat.add_comm] using threshold lo hi t

theorem keep_winner {full child : List Nat} {best : Nat} (inside : best∈child)
    (nested : ∀ x∈child, x∈full) (known : ∀ x∈full, best≤x) :
    best∈child ∧ ∀ x∈child, best≤x := ⟨inside,fun x h=>known x (nested x h)⟩

theorem word_index (loss index base : Nat) (valid : index<base) :
    (loss*base+index)%base=index := by simp [Nat.add_mod,Nat.mod_eq_of_lt valid]

end TSPred.ReducedSignCost
