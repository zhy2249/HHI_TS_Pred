import Std
namespace DQ
inductive S where | z | u | v | w deriving DecidableEq, Repr
open S
def turn : S → Bool → S
  | z, false => z
  | z, true => u
  | u, false => v
  | u, true => w
  | v, false => u
  | v, true => z
  | w, false => w
  | w, true => v
def fee : S → Bool → Nat
  | u, _ | w, _ => 1
  | _, false => 0
  | _, true => 4
def C : S → S | z=>z | u=>v | v=>w | w=>u
def swap : S → S | z=>z | u=>v | v=>u | w=>w
def xorS : S → S → S
 | z, x => x
 | x, z => x
 | u,u | v,v | w,w => z
 | u,v | v,u => w
 | u,w | w,u => v
 | v,w | w,v => u
theorem uniqueStart (s a : S) : xorS s a = C s ↔ s = C a := by
  cases s <;> cases a <;> decide
structure Row where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
deriving DecidableEq, Repr
def atS (r : Row) : S → Nat | z=>r.a | u=>r.b | v=>r.c | w=>r.d
def init : S → Row
 | z => ⟨9,9,9,9⟩
 | u => ⟨9,0,9,9⟩
 | v => ⟨9,9,0,9⟩
 | w => ⟨9,9,9,0⟩
def next (s : S) (r : Row) : Row :=
  let k := min 9 (min r.b r.d + 1)
  ⟨min 9 (min r.a (r.c+4)),min 9 (min (if s=z then 4 else r.a+4) r.c),k,k⟩
def tab (s : S) : Nat → Row
  | 0 => init s
  | n+1 => next s (tab s n)

theorem stepBound (o s : S) (p : Bool) (r : Row) :
    atS (next o r) (turn s p) ≤ atS r s + fee s p := by
  cases s <;> cases p <;> simp [turn,fee,atS,next]
  all_goals first | omega | split <;> omega
-- Paths in the difference automaton. Without a change a zero start stays inactive.
inductive Reach (o : S) : Nat → S → Nat → Prop where
  | first (h : o ≠ z) : Reach o 0 o 0
  | impulse (h : o = z) (n : Nat) : Reach o (n+1) u 4
  | more {n s w} (p : Bool) (h : Reach o n s w) : Reach o (n+1) (turn s p) (w + fee s p)
theorem lower {o s : S} {n w : Nat} (h : Reach o n s w) :
    atS (tab o n) s ≤ w := by
  induction h with
  | first h => cases o <;> simp_all [tab, init, atS]
  | impulse h n => subst o; simp [tab, next, atS]; omega
  | @more n s w p _ ih =>
    exact Nat.le_trans (stepBound o s p (tab o n)) (Nat.add_le_add_right ih _)

set_option maxRecDepth 4096
set_option maxHeartbeats 4000000
theorem fixed (s : S) : next s (tab s 17) = tab s 17 := by cases s <;> decide +kernel
theorem stable (s : S) (n : Nat) : tab s (17+n) = tab s 17 := by
  induction n with
  | zero => rfl
  | succ k ih => rw [Nat.add_succ, tab, ih, fixed]
theorem ends (s : S) :
    atS (tab s 17) (C s) = 9 ∧ atS (tab s 17) (swap (C s)) = 9 := by
  cases s <;> decide +kernel
theorem distance (s t : S) (n w : Nat) (h : Reach s (17+n) t w)
    (stop : t = C s ∨ t = swap (C s)) : 9 ≤ w := by
  have bound := lower h
  rw [stable] at bound
  rcases stop with a|a
  · rwa [a,(ends s).1] at bound
  · rwa [a,(ends s).2] at bound
#print axioms uniqueStart
#print axioms distance
def span (x y : S) : S → S
  | z => z | u => x | v => y | w => xorS x y
theorem cancel (b x y : S) : xorS (xorS b x) (xorS b y) = xorS x y := by
  cases b <;> cases x <;> cases y <;> decide
theorem addSpan (x y a b : S) :
    xorS (span x y a) (span x y b) = span x y (xorS a b) := by
  cases a <;> cases b <;> cases x <;> cases y <;> decide
def valid (P : S → S → Prop) (f : S → S) :=
  ∀ a b, P (xorS a b) (xorS (f a) (f b))
theorem triangle (P : S → S → Prop) (f : S → S) (h : valid P f) :
    valid P (span (xorS (f z) (f u)) (xorS (f z) (f v))) := by
  let x := xorS (f z) (f u)
  let y := xorS (f z) (f v)
  have side (s : S) : P s (span x y s) := by
    cases s
    · have b := h z z
      have hz : ∀ t, xorS t t = z := by intro t; cases t <;> rfl
      rw [hz,hz] at b
      exact b
    · exact h z u
    · exact h z v
    · change P w (xorS (xorS (f z) (f u)) (xorS (f z) (f v)))
      rw [cancel]
      exact h u v
  intro i j
  rw [addSpan]
  exact side (xorS i j)

def point (a : Nat) (m : Int) : Int := 2*m-a
theorem parityStable (a : Nat) (m n r : Int) (h : m-n = 2*r) :
   point a m - point a n = 4*r := by unfold point;omega
theorem costChanged (a b : Nat) (m n : Int)
    (ha : a<2) (hb : b<2) (h : a ≠ b) : point a m ≠ point b n := by
  unfold point;omega
theorem costEven (a : Nat) (m n : Int)
    (h : m%2 ≠ n%2) : point a m - point a n ≥ 2 ∨ point a n - point a m ≥ 2 := by
  unfold point;omega
#print axioms triangle
#print axioms parityStable
#print axioms costChanged
#print axioms costEven
end DQ
