import Std
namespace TQ14Readout

-- Mixed radix address with two incoming phases, direction, and TU role.
def addr (i h r m n a b : Nat) :=
  ((((((i*2+h)*2+r)*3+m)*3+n)*2+a)*2+b)
theorem range (i h r m n a b:Nat) (p:i<2) (q:h<2) (s:r<2)
 (k:m<3) (u:n<3) (t:a<2) (z:b<2) : addr i h r m n a b<288 := by
 unfold addr;omega
theorem recover (i h r m n a b:Nat) (q:h<2) (s:r<2) (k:m<3)
 (u:n<3) (t:a<2) (z:b<2) : let x:=addr i h r m n a b
 x%2=b ∧ x/2%2=a ∧ x/4%3=n ∧ x/12%3=m ∧ x/36%2=r ∧ x/72%2=h ∧ x/144=i := by
 simp only [addr];omega
theorem scanFlip (k:Nat) : (k+2)%4%2=k%2 := by omega
theorem mate (k:Nat) (h:k<4) : ((k+2)%4+2)%4=k := by omega
theorem sameGroup (p i:Nat) (q:i<4) : (p*4+i)/16=p/4 := by omega
theorem lo (j:Nat) : (4*j)%2=0 := by omega
theorem phase (m a:Nat) (h:0<m) (p:a<2) : (2*m-a+1)/2=m := by omega
def pulse (m a:Nat) := if m=0 then 0 else 2*m-a
theorem split_distance (a:Nat) (h:a<2) : pulse 2 a-pulse 1 a=2 := by
 unfold pulse;simp;omega
theorem central (a b:Nat) (x:a<2) (y:b<2) (q:a≠b)
 (m:Nat) (h:m>0) : pulse m a+1=pulse m b ∨ pulse m b+1=pulse m a := by
 unfold pulse;split <;>omega
theorem noInvisible (m a:Nat) (h:0<m) (p:a<2) : pulse m a≥1 := by unfold pulse;split<;>omega
def shift (d t:Nat) := (d*t+32)/64
theorem shiftbound (d t:Nat) (p:t≤8) : shift d t ≤ (d+4)/8 := by
 have a:=Nat.mul_le_mul_left d p;unfold shift;omega
theorem rounderr (d t:Nat) : shift d t*64≤d*t+32 ∧ d*t≤shift d t*64+31 := by unfold shift;omega
theorem recBound (x d:Nat) :
  1≤min 32767 (max 1 (x-d)) ∧ min 32767 (max 1 (x+d))≤32767 := by omega
def benefit (b a t:Int) := 2*b*t-a*t*t
theorem form (a b t:Int) : a*benefit b a t=b*b-(a*t-b)*(a*t-b) := by
 unfold benefit;grind
theorem point (a b t:Int) (h:b≤0) (q:a≥0) (p:t≥0) : benefit b a t≤0 := by
 have x:=Int.mul_nonpos_of_nonpos_of_nonneg h p
 have y:=Int.mul_nonneg (Int.mul_nonneg q p) p
 unfold benefit;grind
theorem maximin (b c t:Int) (k:0≤t) : min (benefit b 1 t) (benefit c 1 t) =
 benefit (min b c) 1 t := by
 by_cases h:b≤c
 · have d:=Int.mul_le_mul_of_nonneg_right h k
   rw [show min b c=b by omega];unfold benefit;grind
 · have g:c≤b:=by omega
   have d:=Int.mul_le_mul_of_nonneg_right g k
   rw [show min b c=c by omega];unfold benefit;grind
end TQ14Readout
#print axioms TQ14Readout.range
#print axioms TQ14Readout.recover
#print axioms TQ14Readout.scanFlip
#print axioms TQ14Readout.mate
#print axioms TQ14Readout.sameGroup
#print axioms TQ14Readout.lo
#print axioms TQ14Readout.phase
#print axioms TQ14Readout.split_distance
#print axioms TQ14Readout.central
#print axioms TQ14Readout.noInvisible
#print axioms TQ14Readout.shiftbound
#print axioms TQ14Readout.rounderr
#print axioms TQ14Readout.recBound
#print axioms TQ14Readout.form
#print axioms TQ14Readout.point
#print axioms TQ14Readout.maximin
