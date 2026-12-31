import Std
namespace TQ11Count
-- Pascal recurrence of the number of possible supports.
def choose : Nat → Nat → Nat
 | 0,0 => 1
 | 0,_+1 => 0
 | _+1,0 => 1
 | n+1,k+1 => choose n k + choose n (k+1)
theorem unit (n : Nat) : choose n 0=1 := by cases n <;> rfl
theorem past (n k : Nat) (h : k>n) : choose n k=0 := by
  induction n generalizing k with
  | zero => cases k <;> first | omega | rfl
  | succ n ih =>
    cases k with
    | zero => omega
    | succ k =>
      rw [choose,ih k (by omega),ih (k+1) (by omega)]
theorem exact (n : Nat) : choose n n=1 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [choose,ih,past n (n+1) (by omega)]
theorem positive (n k : Nat) (h : k≤n) : choose n k>0 := by
  induction n generalizing k with
  | zero => rw [show k=0 by omega,unit];omega
  | succ n ih =>
    cases k with
    | zero => rw [unit];omega
    | succ k => rw [choose];have := ih k (by omega);omega
-- Absolute code index is a support rank followed by a mark rank.
def idx (n k h r s : Nat) := r*choose k h+s+0*n
def volume (n k h : Nat) := choose n k * choose k h
theorem in_volume (n k h r s : Nat) (u : r<choose n k) (v : s<choose k h) :
    idx n k h r s < volume n k h := by
  have q := Nat.mul_le_mul_right (choose k h) (show r+1≤choose n k by omega)
  rw [Nat.add_mul,Nat.one_mul] at q
  simp only [idx,volume,Nat.zero_mul];omega
theorem recover_support (n k h r s : Nat) (v : s<choose k h) :
    idx n k h r s / choose k h=r := by
  have p : 0 < choose k h := by omega
  simp only [idx,Nat.zero_mul,Nat.add_zero]
  rw [Nat.add_comm,Nat.mul_comm r,Nat.add_mul_div_left _ _ p,Nat.div_eq_of_lt v]
  omega
theorem recover_mark (n k h r s : Nat) (v : s<choose k h) :
    idx n k h r s % choose k h=s := by
  simp only [idx,Nat.zero_mul,Nat.add_zero]
  rw [Nat.add_comm,Nat.mul_comm r,Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt v]
theorem unique (n k h r s a b : Nat) (u : s<choose k h) (v : b<choose k h)
    (e : idx n k h r s=idx n k h a b) : r=a ∧ s=b := by
  have t:=recover_support n k h r s u
  have q:=recover_mark n k h r s u
  rw [e,recover_support n k h a b v] at t
  rw [e,recover_mark n k h a b v] at q
  omega
theorem volume_example : volume 4 2 1=12 ∧ volume 8 4 2=420 := by decide
theorem cases2 : volume 2 0 0+volume 2 1 0+volume 2 1 1+
   volume 2 2 0+volume 2 2 1+volume 2 2 2=9 := by decide

-- Cost accounting in a common fractional bit unit.
theorem charge (x y z a b : Int) : (x-a)+(y-b)+z=(x+y+z)-(a+b) := by omega
theorem reserve (x y a b : Int) (h : x-y≥a+b) : x-y-a≥b := by omega
theorem attribution (reference fixed model packed : Int) :
   reference-packed=(reference-fixed)+(fixed-model)+(model-packed) := by omega
theorem stability (a b e f c : Int) (h : f-e≤c) (t : a-b>c) : a+e>b+f := by omega
theorem crossover (A B w d : Int) (h : d>0)
   (u : A*d-B*d≥w*d) : A-B≥w := by
  by_cases x : A-B≥w
  · exact x
  · have v:= Int.mul_pos (show w-(A-B)>0 by omega) h
    grind
end TQ11Count
#print axioms TQ11Count.unit
#print axioms TQ11Count.past
#print axioms TQ11Count.exact
#print axioms TQ11Count.positive
#print axioms TQ11Count.in_volume
#print axioms TQ11Count.recover_support
#print axioms TQ11Count.recover_mark
#print axioms TQ11Count.unique
#print axioms TQ11Count.volume_example
#print axioms TQ11Count.cases2
#print axioms TQ11Count.charge
#print axioms TQ11Count.reserve
#print axioms TQ11Count.attribution
#print axioms TQ11Count.stability
#print axioms TQ11Count.crossover
