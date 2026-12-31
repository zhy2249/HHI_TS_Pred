import Std
namespace TQ11Law
-- Terminal labels can stand for an empty site, a unit, or a continuation.
inductive Choice where
  | stop
  | split (p : Int) (l r : Choice)
def mass (b : Int) : Choice → Int
  | .stop => 1
  | .split p l r => (b-p)*mass b l + p*mass b r
def level : Choice → Nat
  | .stop => 0
  | .split _ l r => 1 + max (level l) (level r)
-- Refining shorter paths by a full free factor lifts all leaves to one denominator.
def total (b : Int) : Nat → Choice → Int
  | 0,_ => 1
  | n+1,.stop => b^(n+1)
  | n+1,.split p l r => (b-p)*total b n l + p*total b n r
theorem kraft (b : Int) (t : Choice) (n : Nat) : total b n t=b^n := by
  induction n generalizing t with
  | zero => simp [total]
  | succ k ih =>
    cases t with
    | stop => rfl
    | split p l r => rw [total,ih,ih,Int.pow_succ];grind
theorem simple (p q r s t u : Int) :
    level (.split p (.split q .stop (.split r .stop .stop))
       (.split s (.split t .stop (.split u .stop .stop)) .stop)) = 4 := by rfl

-- No reversal of a witness word is needed to change the packet boundaries.
def clip (a : Int) := min 511 (max 0 a)
theorem live (z : Int) : 0 ≤ clip z ∧ clip z≤511 := by unfold clip;omega
theorem mirror (z : Int) : clip (511-z)=511-clip z := by unfold clip;omega
theorem restore (a : Int) (h : 0≤a) (k : a≤511) : clip a=a := by unfold clip;omega

-- Grouped paths consume exactly the responses they replace.
def flow {S A : Type} (U:S → A → S) (s:S) (a : List A) := a.foldl U s
theorem same {S A : Type} (u:S → A → S) (s:S) (l r : List A) :
  flow u s (l++r)=flow u (flow u s l) r := by simp [flow]
theorem many {S A : Type} (u:S → A → S) (s:S) (packets : List (List A)) :
  flow u s (packets.flatten)=packets.foldl (flow u) s := by
  induction packets generalizing s with
  | nil => rfl
  | cons l p ih =>
    rw [List.flatten_cons,same,ih]; rfl
theorem late {S A : Type} (u:S → A → S) (s:S) (l r : List A) (e : l=r) :
  flow u s l=flow u s r := by rw [e]
theorem triangle (x y z : Int) : max 0 (x-y)+max 0 (y-z)≥max 0 (x-z) := by omega
theorem monotone (a b s : Int) (h : 0≤s) (e : a≤b) : a*s≤b*s := by
  exact Int.mul_le_mul_of_nonneg_right e h
end TQ11Law
#print axioms TQ11Law.kraft
#print axioms TQ11Law.simple
#print axioms TQ11Law.live
#print axioms TQ11Law.mirror
#print axioms TQ11Law.restore
#print axioms TQ11Law.same
#print axioms TQ11Law.many
#print axioms TQ11Law.late
#print axioms TQ11Law.triangle
#print axioms TQ11Law.monotone
