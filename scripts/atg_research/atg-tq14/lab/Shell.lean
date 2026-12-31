import Std
namespace TQ14Shell
-- Signed two-pulse boundary in L1. One advance interchanges split and merged supports.
abbrev Point:=Int×Int
def at8 : Fin 8 → Point
 | 0 => (2,0)
 | 1 => (1,1)
 | 2 => (0,2)
 | 3 => (-1,1)
 | 4 => (-2,0)
 | 5 => (-1,-1)
 | 6 => (0,-2)
 | 7 => (1,-1)
def right (i:Fin 8) := (i+1:Fin 8)
def left (i:Fin 8) := (i+7:Fin 8)
def occ (v:Point) := (if v.1=0 then 0 else 1:Nat)+(if v.2=0 then 0 else 1)
def mass (v:Point) := v.1.natAbs+v.2.natAbs
def opposite (v:Point) : Point := (-v.1,-v.2)
theorem l1 : ∀i, mass (at8 i)=2 := by decide
theorem complete (x y : Int) (k:mass (x,y)=2) : ∃ i:Fin 8, at8 i=(x,y) := by
 change x.natAbs+y.natAbs=2 at k
 have h:(x=2∧y=0)∨(x=1∧y=1)∨(x=0∧y=2)∨(x= -1∧y=1)∨(x= -2∧y=0)∨
   (x= -1∧y= -1)∨(x=0∧y= -2)∨(x=1∧y= -1) := by omega
 rcases h with w | w | w | w | w | w | w | w <;>
    rcases w with ⟨rfl,rfl⟩ <;>decide
theorem unique : ∀i j:Fin 8, at8 i=at8 j → i=j := by decide
theorem inverse : ∀i:Fin 8, left (right i)=i ∧ right (left i)=i := by decide
theorem polarity : ∀i:Fin 8, at8 (i+4)=opposite (at8 i) := by decide
theorem changed : ∀i:Fin 8, occ (at8 i) + occ (at8 (right i))=3 := by decide
theorem flip : ∀i:Fin 8, (at8 i).1.natAbs%2≠(at8 (right i)).1.natAbs%2 ∧
                          (at8 i).2.natAbs%2≠(at8 (right i)).2.natAbs%2 := by decide
theorem exit : ∀i:Fin 8, mass (at8 i)%2=mass (at8 (right i))%2 := by decide

def diff (u v:Int) := min u v-min 0 (u+v)
theorem benefit (d r:Int) : min 0 (d+r)-min d r =
  (max (d-r) (r-d) - max (d+r) (-(d+r)))/2 := by omega
theorem favorable (d r:Int) : min 0 (d+r)-min d r>0 ↔
 (d<0 ∧ r>0) ∨ (d>0 ∧ r<0) := by omega
theorem equal_rate (d:Int) : min 0 (d+0)-min d 0=0 := by omega
theorem opposite_signs (d r:Int) (h:0≤d) (p:r≤0) :
 min 0 (d+r)-min d r=min d (-r) := by omega
theorem fee (d r f:Int) :
 min 0 (d+r) - min (min 0 (d+r)) (min d r+f) =
 max 0 (min 0 (d+r)-min d r-f) := by omega
theorem exchange (a b x:Int) (h:b>a) : x-a>x-b := by omega
theorem pay (a b c:Int) :
 a-min (a+1) (b+c+1)=max 0 (a-b-c)-1 := by omega
end TQ14Shell
#print axioms TQ14Shell.l1
#print axioms TQ14Shell.complete
#print axioms TQ14Shell.unique
#print axioms TQ14Shell.inverse
#print axioms TQ14Shell.polarity
#print axioms TQ14Shell.changed
#print axioms TQ14Shell.flip
#print axioms TQ14Shell.exit
#print axioms TQ14Shell.benefit
#print axioms TQ14Shell.favorable
#print axioms TQ14Shell.equal_rate
#print axioms TQ14Shell.opposite_signs
#print axioms TQ14Shell.fee
#print axioms TQ14Shell.exchange
#print axioms TQ14Shell.pay
