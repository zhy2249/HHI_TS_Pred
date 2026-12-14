module
public import Std
@[expose] public section
namespace TSPred.CrossedTime

/-- Two physical cores and two waves. Order of fields is first
    core A candidate, core B control, then A control, B candidate. -/
structure Pair where
  a : Nat
  b : Nat
  c : Nat
  d : Nat

def ratioBelow (s : Pair) (u v : Nat) :=
  v*v*(s.a*s.d) < u*u*(s.b*s.c)

def time (x y h k control trial : Nat) : Pair :=
  ⟨x*h*trial,y*h*control,x*k*control,y*k*trial⟩

theorem square (s t : Nat) : s*s < t*t ↔ s<t := by
  constructor
  · intro le
    by_cases h : s<t
    · exact h
    have a : t≤s := by omega
    have := Nat.mul_le_mul a a
    omega
  · intro lt
    exact Nat.mul_lt_mul_of_lt_of_le lt (Nat.le_of_lt lt) (by omega)

/-- Identical multiplicative effects shared by each core and wave
    disappear from the crossed geometric estimate. Residual workload
    changes, scheduling noise and interactions are not modeled. -/
theorem cancel (x y h k control trial u v : Nat)
    (hx : 0<x) (hy : 0<y) (hh : 0<h) (hk : 0<k) :
    ratioBelow (time x y h k control trial) u v ↔ v*trial < u*control := by
  have p:=Nat.mul_pos (Nat.mul_pos hx hy) (Nat.mul_pos hh hk)
  have q:=Nat.mul_lt_mul_left p (b:=v*trial*(v*trial)) (c:=u*control*(u*control))
  rw [square] at q
  simpa only [ratioBelow,time,Nat.mul_left_comm,Nat.mul_comm,Nat.mul_assoc] using q

end TSPred.CrossedTime
