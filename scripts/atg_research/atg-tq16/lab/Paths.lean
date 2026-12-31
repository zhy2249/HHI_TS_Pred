import Std
namespace TQ16Paths
def optimum {α:Type} (f:α → Int) (x:α) := ∀y, f x≤f y
def extend {α β:Type} (f:α → Int) (g:β → Int) (p:α × β) :=
 f p.1 + g p.2
theorem branch {α β:Type} (f:α → Int) (g:β → Int) (x:α) (y:β)
 (h:optimum f x) (k:optimum g y) : optimum (extend f g) (x,y) := by
 intro p
 exact Int.add_le_add (h p.1) (k p.2)
theorem prune (a b r:Int) (ha:a≤b) : a+r≤b+r := by omega
theorem pruneCost (a b r s t:Int) (ha:a≤b) (p:r-s≤t) : a+r≤b+s+t := by omega
theorem split {α β:Type} (C:α → β → Int) (q:α → β) (mode:α)
 (h:∀j,optimum (C j) (q j)) (m:optimum (fun j => C j (q j)) mode) :
 ∀j k, C mode (q mode)≤C j k := by
 intro j k
 exact Int.le_trans (m j) (h j k)
theorem dominates (a b c:Int) : min (min a b) c=min a (min b c) := by omega
theorem validPrice (on fee removed:Int) (h:on≤removed) :
 (removed-fee)-on=removed-on-fee ∧ 0≤removed-on := by omega
theorem gap (u v w:Int) (a:u≤v) (b:v≤w) : 0≤v-u ∧ 0≤w-v ∧ w-u=(v-u)+(w-v) := by omega
theorem strictFlip (x y p q:Int) : x-p<y-q ↔ x-y<p-q := by omega
theorem noBenefit (a b mask:Int) (p:a≤b) (q:0≤mask) :
 min a (b+mask)=a := by omega
def width (s:Nat) := if s≤6 then 1 else if s≤32 then 4 else 6
theorem active (s j:Nat) (h:j<width s) :
 (s≤6 ∧ j=0) ∨ (6<s ∧ s≤32 ∧ j<4) ∨ (32<s ∧ j<6) := by
 unfold width at h;split at h
 · omega
 · split at h <;> omega
def prefix6 (k:Nat) : Nat := if k<2 then k*2 else k+2
def contains (k b:Nat) := if k<2 then k*2≤b ∧ b≤k*2+1 else b=k+2
theorem recover6 (j k b:Nat) (a:contains j b) (z:contains k b) : j=k := by
 unfold contains at *;split at a <;> split at z <;> omega
theorem full6 (b:Nat) (h:b<8) : ∃k, k<6 ∧ contains k b := by
 by_cases p:b<4
 · refine ⟨b/2, ?_, ?_⟩
   · omega
   · unfold contains;split <;> omega
 · refine ⟨b-2, ?_, ?_⟩
   · omega
   · unfold contains;split <;> omega
end TQ16Paths
#print axioms TQ16Paths.branch
#print axioms TQ16Paths.prune
#print axioms TQ16Paths.pruneCost
#print axioms TQ16Paths.split
#print axioms TQ16Paths.dominates
#print axioms TQ16Paths.validPrice
#print axioms TQ16Paths.gap
#print axioms TQ16Paths.strictFlip
#print axioms TQ16Paths.noBenefit
#print axioms TQ16Paths.active
#print axioms TQ16Paths.recover6
#print axioms TQ16Paths.full6
