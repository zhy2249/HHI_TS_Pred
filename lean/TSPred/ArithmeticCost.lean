module
public import TSPred.NativePartition
@[expose] public section
namespace TSPred.ArithmeticCost

/-- The odd-width values are a finite native table. Even widths are derived
    by an exact one-bit shift; the telescoping theorem needs no log approximation. -/
def potential (odd : Nat→Int) (r : Nat) : Int :=
  if r=0 then 0 else if r%2=0 then 32768+potential odd (r/2) else odd r
termination_by r
decreasing_by omega

theorem double (f : Nat→Int) (r : Nat) (positive : 0<r) :
    potential f (2*r)=32768+potential f r := by
  rw [potential]
  simp [show 2*r≠0 by omega]

theorem shift (f : Nat→Int) (r k : Nat) (positive : 0<r) :
    potential f (r*2^k)=32768*(k:Int)+potential f r := by
  induction k with
  | zero=>simp
  | succ k ih=>
    have h : 0<r*2^k:=Nat.mul_pos positive (Nat.two_pow_pos _)
    rw [Nat.pow_succ,show r*(2^k*2)=2*(r*2^k) by ac_rfl,double f _ h,ih]
    grind

structure Event where
  before : Nat
  width : Nat
  shiftBits : Nat
inductive Chain : Nat→Nat→List Event→Prop where
  | nil (r) : Chain r r []
  | cons {r w k stop tail} (positive : 0<w) (next : Chain (w*2^k) stop tail) :
      Chain r stop (⟨r,w,k⟩::tail)

def price (f : Nat→Int) (xs : List Event) := (xs.map fun e=>potential f e.before-potential f e.width).sum
def bits (xs : List Event) := (xs.map Event.shiftBits).sum

theorem exact_chain (f : Nat→Int) {r fin : Nat} {xs : List Event} (h : Chain r fin xs) :
    price f xs=32768*(bits xs:Int)+potential f r-potential f fin := by
  induction h with
  | nil=>simp [price,bits]
  | @cons r w k stop tail pos _ ih=>
    have edge:=shift f w k pos
    simp only [price,bits,List.map_cons,List.sum_cons,Int.natCast_add] at ih ⊢
    grind

/-- Bypass and explicit alignment are included by their measured before/after
    potentials as well. Flush and NAL escaping are charged from the file. -/
theorem whole_file (shiftA shiftB flushA flushB escapeA escapeB headerA headerB : Int) :
    (shiftB+flushB+escapeB+headerB)-(shiftA+flushA+escapeA+headerA)=
     (shiftB-shiftA)+(flushB-flushA)+(escapeB-escapeA)+(headerB-headerA) := by omega

def renormLps (w : Nat) :=
  if w<8 then 6 else if w<16 then 5 else if w<32 then 4 else if w<64 then 3 else if w<128 then 2 else 1

theorem lps_range {w : Nat} (valid : 1≤w ∧ w≤255) : 64≤w*2^(renormLps w) ∧ w*2^(renormLps w)≤510 := by
  unfold renormLps
  repeat' first | split | omega

theorem next_range (r j : Nat) (legal : 64≤r ∧ r≤510) (row : j≤511) :
    let lps:=1+r*min j (511-j)/512
    let m:=r-lps
    (64≤lps*2^(renormLps lps) ∧ lps*2^(renormLps lps)≤510) ∧
    (64≤(if m<256 then 2*m else m) ∧ (if m<256 then 2*m else m)≤510) := by
  have b : min j (511-j)≤255 := by omega
  have h:=Nat.mul_le_mul_left r b
  have a : 1≤1+r*min j (511-j)/512 ∧ 1+r*min j (511-j)/512≤255 := by omega
  exact ⟨lps_range a,by split <;> omega⟩

end TSPred.ArithmeticCost
