module
public import Std

/-! R31. Refine the decoded common residual amplitude on the final native sample grid.
    Offset and coefficient sign are integers. The source sample is used only for
    encoder-side distortion and the signalled picture selection. -/
@[expose] public section
namespace TSPred.AmplitudeCentroid

def clamp (lo hi x : Int) := min hi (max lo x)
def corrected (lo hi x sign d : Int) := clamp lo hi (x+sign*d)
def square (x : Int) := x*x
def delta (org rec out : Int) := square (out-org)-square (rec-org)

theorem exact_delta (o x y : Int) :
    delta o x y = square (y-x)-2*(o-x)*(y-x) := by
  unfold delta square
  grind

theorem zero_offset {lo hi x : Int} (inside : lo ≤ x ∧ x ≤ hi) (sgn : Int) :
    corrected lo hi x sgn 0 = x := by unfold corrected clamp;omega

theorem unit_response (lo hi x s d : Int) (inside : lo ≤ x ∧ x ≤ hi)
    (sign : s=1 ∨ s= -1) (quantum : d=1 ∨ d= -1) :
    let y := corrected lo hi x s d
    y=x ∨ y=x+s*d := by
  rcases sign with h|h <;> rcases quantum with g|g <;> subst s <;> subst d <;>
    simp [corrected,clamp] <;> omega

def winner (minus plus : Int) : Int :=
  if minus<0 ∧ minus≤plus then -1 else if plus<0 then 1 else 0

def value (minus plus d : Int) := if d= -1 then minus else if d=1 then plus else 0

theorem minimum (minus plus d : Int) :
    value minus plus (winner minus plus) ≤ value minus plus d := by
  unfold winner value
  repeat' split
  all_goals omega

theorem disjoint_minimum (classes : List (Int×Int)) (offsets : Int×Int → Int) :
    (classes.map (fun c => value c.1 c.2 (winner c.1 c.2))).sum ≤
    (classes.map (fun c => value c.1 c.2 (offsets c))).sum := by
  induction classes with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons]
    have := minimum x.1 x.2 (offsets x)
    omega

/-- Every active picture uses the same trit payload width for the specified scope.
    Activation compares that entire overhead to the best vector, and the inactive
    zero-vector remains a competitor. The picture flag is common to these arms. -/
def activate (encodedDifference : Rat) (bits : Nat) := decide (encodedDifference+(bits:Rat)<0)

theorem switch_min (d : Rat) (bits : Nat) :
    (if activate d bits then d+(bits:Rat) else 0) = min 0 (d+(bits:Rat)) := by
  unfold activate
  split <;> grind

def pack : List Nat → Nat
  | [] => 0
  | a::xs => a+3*pack xs

theorem trits_fit (xs : List Nat) (legal : ∀ a ∈ xs,a<3) : pack xs < 3^xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    have head:=legal x (by simp)
    have tail:=ih (fun a h => legal a (by simp [h]))
    simp only [pack,List.length_cons,Nat.pow_succ];omega

theorem unpack_head (x : Nat) (xs : List Nat) (legal : x<3) :
    pack (x::xs)%3=x ∧ pack (x::xs)/3=pack xs := by
  change (x+3*pack xs)%3=x ∧ (x+3*pack xs)/3=pack xs
  omega

end TSPred.AmplitudeCentroid
