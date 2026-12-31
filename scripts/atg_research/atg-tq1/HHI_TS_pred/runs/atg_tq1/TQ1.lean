import Std

namespace TQ1
-- State order is (low, high). A word is listed in scan order 5,4,3,2,1.
structure Word where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
  e : Nat
def nz (a : Nat) := if a > 0 then 1 else 0
def mass (w : Word) := w.a+w.b+w.c+w.d+w.e
def count (w : Word) := nz w.a+nz w.b+nz w.c+nz w.d+nz w.e
def even (w : Word) := (w.b+w.d)%2
def receipt (w : Word) := (mass w, count w, even w)
def step (s : Nat × Nat) (a : Nat) := ((s.2+a)%2,s.1)
def finish (s : Nat × Nat) (w : Word) :=
  step (step (step (step (step s w.a) w.b) w.c) w.d) w.e
def out (s : Nat × Nat) (w : Word) :=
  (5 + mass w, count w, finish s w)
theorem state_expr (s : Nat × Nat) (w : Word) :
    finish s w = ((s.2+w.a+w.c+w.e)%2, (s.1+w.b+w.d)%2) := by
  simp only [finish, step, Prod.mk.injEq]
  omega
theorem interface_iff (s : Nat × Nat) (w z : Word) :
    out s w = out s z ↔ receipt w = receipt z := by
  simp only [out, state_expr, receipt, mass, even, Prod.mk.injEq]
  omega
theorem two_flips (s : Nat × Nat) (a b c : Nat) :
    step (step (step s a) b) c = step (step (step s c) b) a := by
  simp only [step, Prod.mk.injEq]
  constructor
  · omega
  · trivial
def sig (m : Nat) := min 5 ((m+1)/2)
theorem one_probe (m n : Nat) :
    (sig m = sig n ∧ sig (m+1) = sig (n+1)) ↔ min m 9 = min n 9 := by
  unfold sig
  omega
theorem saturation (m n t : Nat) (he : min m 9 = min n 9) :
    sig (m+t) = sig (n+t) := by
  unfold sig
  omega
theorem budget (b c h : Nat) (hpos : 0 < h) :
    min (b-7) (8*(h-1)+1) = min (c-7) (8*(h-1)+1) ↔
    (∀ k : Nat, 8 ≤ k → k ≤ 8*h → (k ≤ b ↔ k ≤ c)) := by
  constructor
  · intro eq k low high
    omega
  · intro all
    have x := all (b+1)
    have y := all (c+1)
    have z := all 8
    omega
-- With two unit levels the class even=0 has two components.
-- A change of the occupied parity group forces at least four coordinates to change.
def different (a b : Nat) := if a = b then 0 else 1
def edits (w z : Word) := different w.a z.a + different w.b z.b +
  different w.c z.c + different w.d z.d + different w.e z.e
theorem need_four (w z : Word)
    (hw : receipt w = (2,2,0)) (hz : receipt z = (2,2,0))
    (hw0 : w.b+w.d = 0) (hz2 : z.b+z.d = 2) : 4 ≤ edits w z := by
  simp only [receipt,mass,count,even,Prod.mk.injEq] at hw hz
  have zero1 : ∀ a, different 0 a = nz a := by
    intro a
    simp only [different,nz]
    split <;> split <;> omega
  have zero2 : ∀ a, different a 0 = nz a := by
    intro a
    simp only [different,nz]
    split <;> split <;> omega
  have wb : w.b = 0 := by omega
  have wd : w.d = 0 := by omega
  have za : z.a = 0 := by omega
  have zc : z.c = 0 := by omega
  have ze : z.e = 0 := by omega
  have n0 : nz 0 = 0 := by decide
  simp only [edits, wb, wd, za, zc, ze, zero1, zero2, n0] at *
  omega
-- Integer-scaled local costs. No independence assumed for the true price errors.
theorem regret (g₀ g₁ r₀ r₁ eps spread : Int)
    (screen : g₁ ≤ g₀ + eps) (err : r₁-r₀ ≤ spread) :
    (g₁+r₁) - (g₀+r₀) ≤ eps+spread := by omega
#print axioms interface_iff
#print axioms need_four
#print axioms one_probe
#print axioms budget
#print axioms two_flips
#print axioms saturation
#print axioms regret
end TQ1
