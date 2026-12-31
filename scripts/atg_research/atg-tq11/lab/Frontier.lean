import Std
namespace TQ11Front
-- Prefix length is bounded; no stop symbol is needed at the maximum.
def len (x cap : Nat) := x + if x<cap then 1 else 0
def seen (x j : Nat) := min x j
def active (x t : Nat) := decide (t<x)
theorem cap_ok (x h : Nat) (e : x≤h) : len x h≤h := by unfold len; split <;>omega
theorem last_implicit (h : Nat) : len h h=h := by unfold len;split <;>omega
theorem at_start (h : Nat) (e : 0<h) : len 0 h=1 := by unfold len;split <;>omega
theorem rect (x y : Nat) : min x y + max x y=x+y := by omega
theorem savings (x y a b : Nat) :
    len x a + len y b - max (len x a) (len y b) = min (len x a) (len y b) := by omega
theorem sync (x t : Nat) : seen x (t+1) = seen x t + (active x t).toNat := by
  unfold seen active; by_cases h : t<x
  · simp [h];omega
  · simp [h];omega
theorem recover (x c : Nat) (_hx : x≤c) : seen x (len x c)=x := by
  unfold len seen;split <;>omega
theorem available (x j : Nat) : seen x j ≤ j := by unfold seen;omega
theorem greater (x u t : Nat) (h : seen x t < t) (e : seen x t=seen u t) :
    x=u := by unfold seen at *;omega
theorem closed (x c t : Nat) (_h : x≤c) (k : len x c ≤ t) : seen x t=x := by
  unfold len at k; unfold seen;split at k <;>omega

def joint (x y : Bool) : Nat := 2*x.toNat+y.toNat
theorem joint_bound (x y : Bool) : joint x y<4 := by cases x <;>cases y <;>decide
theorem joint_recover (x y : Bool) : joint x y/2=x.toNat ∧ joint x y%2=y.toNat := by
  cases x <;>cases y <;>decide
theorem ordinal (x y a b : Bool) (e : joint x y = joint a b) : x=a ∧ y=b := by
  cases x <;>cases y <;>cases a <;>cases b <;>revert e <;>decide

abbrev S:=Bool × Bool
def dq (s:S) (p:Bool):S := (xor s.2 p,s.1)
def walk (s:S) (l:List Bool) := l.foldl dq s
theorem paired (a b u v : Bool) : dq (dq (a,b) u) v=(xor a v,xor b u) := rfl
theorem doubleZero (s:S) : dq (dq s false) false=s := by
  rcases s with ⟨a,b⟩;cases a <;> cases b <;>decide
theorem skip (s:S) (k : Nat) : walk s (List.replicate (2*k) false)=s := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [show 2*(k+1)=2*k+1+1 by omega,List.replicate_succ,List.replicate_succ]
    change walk (dq (dq s false) false) _=s
    rw [doubleZero,ih]
theorem sameSuffix (s:S) (l t : List Bool) (h : l=t) (u : List Bool) :
    walk s (l++u)=walk s (t++u) := by rw [h]

-- Separate adaptive states may be visited in either order as long as order within each is preserved.
def left {A B : Type} (f : A → A) (x : A × B) := (f x.1,x.2)
def right {A B : Type} (g : B → B) (x : A × B) := (x.1,g x.2)
theorem commute {A B : Type} (f : A → A) (g : B → B) (s : A × B) :
    left f (right g s) = right g (left f s) := rfl
theorem separate {A B : Type} (f : A → A) (g : B → B) (s : A × B) :
    (left f (right g s)).1=f s.1 ∧ (right g (left f s)).2=g s.2 := by constructor <;> rfl
theorem shared_not_commutative :
    (fun x : Nat => x+1) ((fun x => 2*x) 0) ≠ (fun x => 2*x) ((fun x => x+1) 0) := by decide
end TQ11Front
#print axioms TQ11Front.cap_ok
#print axioms TQ11Front.last_implicit
#print axioms TQ11Front.at_start
#print axioms TQ11Front.rect
#print axioms TQ11Front.savings
#print axioms TQ11Front.sync
#print axioms TQ11Front.recover
#print axioms TQ11Front.available
#print axioms TQ11Front.greater
#print axioms TQ11Front.closed
#print axioms TQ11Front.joint_bound
#print axioms TQ11Front.joint_recover
#print axioms TQ11Front.ordinal
#print axioms TQ11Front.paired
#print axioms TQ11Front.doubleZero
#print axioms TQ11Front.skip
#print axioms TQ11Front.sameSuffix
#print axioms TQ11Front.commute
#print axioms TQ11Front.separate
#print axioms TQ11Front.shared_not_commutative
