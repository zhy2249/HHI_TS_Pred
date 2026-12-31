import Std
namespace TQ16Scarcity
def gain (a b:Int) := max 0 (a-b)
theorem seat (a b c:Int) (z:a≤b) :
 a-min b c=gain a c-gain (min b c) a := by unfold gain; omega
theorem harm (a b c:Int) (z:a≤b) :
 gain (min b c) a=min (b-a) (gain c a) := by unfold gain; omega
theorem multi (a b c:Int) (z:a≤b) :
 min a c≤min b c ∧ min b c-min a c≤b-a := by omega
theorem paired (x y u v r s:Int)
 (a:x≤u) (b:u≤y) (c:r≤v) (d:v≤s) : x-s≤u-v ∧ u-v≤y-r := by omega
theorem pairedGain (a b c d e f:Int)
 (h:a-b≤c-d) (k:c-d≤e-f) :
 min a (min c e)-max b (max d f)≤a-b ∧ e-f≤max a (max c e)-min b (min d f) ∧ a-b≤e-f := by omega
theorem addMaps (a b c d : Int) (h:a≤b) (k:c≤d) :
 a+c≤b+d := Int.add_le_add h k
theorem share (d a b c:Int) : min d (min a (min b c))=min (min d a) (min c b) := by omega
theorem separate (p q t:Int) :
 p-min q (p+t) = -min (q-p) t := by omega
theorem orientation {α:Type} (f:α → Int) (p g:α → α) (inv:∀x,p (g x)=x)
 (a b:α) (a0:∀x,f a≤f x) (b0:∀x,f (p b)≤f (p x)) : f a=f (p b) := by
 have l:=b0 (g a)
 rw [inv] at l
 exact Int.le_antisymm (a0 (p b)) l
theorem competition {α:Type} (cost:α → Int) (m:α) (best:∀x,cost m≤cost x)
 (perm:α → α) (j:α) : cost m≤cost (perm j) := best _
theorem nesting (a b c:Int) (p:a≤b) : gain b c-gain a c≤b-a := by unfold gain;omega
end TQ16Scarcity
#print axioms TQ16Scarcity.seat
#print axioms TQ16Scarcity.harm
#print axioms TQ16Scarcity.multi
#print axioms TQ16Scarcity.paired
#print axioms TQ16Scarcity.pairedGain
#print axioms TQ16Scarcity.addMaps
#print axioms TQ16Scarcity.share
#print axioms TQ16Scarcity.separate
#print axioms TQ16Scarcity.orientation
#print axioms TQ16Scarcity.competition
#print axioms TQ16Scarcity.nesting
