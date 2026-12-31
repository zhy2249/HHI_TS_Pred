import Std

namespace TQ9Label
def phase (s : Nat) := s%2
def z (s : Nat) := s/2 + 2*(s%2)
def o (s : Nat) := 1 - s/2 + 2*(s%2)
def project (t : Nat) := if t=2 then 0 else t
def flip (t : Nat) := if t=0 then 2 else if t=2 then 0 else t
def ctx (t : Nat) := if t%2=0 then 0 else 1+t/2

theorem neutral_end (s : Nat) (hs : s<4) :
    phase (flip s)=phase s ∧ ctx (flip s)=ctx s ∧
    phase (project s)=phase s ∧ ctx (project s)=ctx s := by
  unfold ctx phase project flip
  grind

theorem odd_destination (s : Nat) (h : s<4) :
    o s < 4 ∧ z s < 4 ∧ o s ≠ z s ∧ phase (o s) ≠ phase (z s) := by
  unfold o z phase; omega

theorem label (n : Nat) (h : 0<n) : 2*((n+1)/2) - (n%2)=n := by omega
theorem parity_arc (m a : Nat) (h : m>0) (j : a≤1) :
    (2*m-a)%2=a ∧ (2*m-a+1)/2=m := by omega
theorem same_destination (m a n : Nat) (h : m>0) (k : n>0) (j : a≤1) :
    (2*m-a)%4=(2*n-a)%4 ↔ m%2=n%2 := by omega
theorem zero_pair (s : Nat) (h : s<4) : z (z s) = s := by unfold z; omega
theorem preserve_zero (s : Nat) (h : s<4) : z s<4 := by unfold z; omega
theorem even_slot (s : Nat) (h : s<4) : project (o s)=project (flip (o s)) := by
  have h' := (odd_destination s h).1
  unfold flip project; grind

-- Width of the old and new candidate window in units of 1/4 of a quantizer step.
def cost (u t : Nat) : Nat := if u < t then 2 else 4
theorem no_growth (u : Nat) : cost u 7 ≤ cost u 6 := by unfold cost; grind

-- Explicitly check the two launch weights and positive interpolation at the first level.
def interp (p q t : Int) : Int := (1024*p+t*(q-p))/1024
theorem entry (p q : Int) : interp p q (31-128)=(1121*p-97*q)/1024 := by
  unfold interp; congr 1; grind
theorem unit_odd (p q : Int) : interp p q (63+32)=(929*p+95*q)/1024 := by
  unfold interp; congr 1; grind
theorem unit_even (p q : Int) : interp p q (31-64)=(1057*p-33*q)/1024 := by
  unfold interp; congr 1; grind
theorem bounded_launch (p q : Int) (h : p≥2) (lo : p≤q) (hi : q≤2*p) :
    0<interp p q (-97) ∧ interp p q (-97) ≤ p := by unfold interp; omega

theorem threshold_guard (oldPrice oldGain tol : Int) :
    oldGain > oldPrice + tol → oldGain - tol > oldPrice := by omega
end TQ9Label
#print axioms TQ9Label.neutral_end
#print axioms TQ9Label.odd_destination
#print axioms TQ9Label.label
#print axioms TQ9Label.parity_arc
#print axioms TQ9Label.same_destination
#print axioms TQ9Label.zero_pair
#print axioms TQ9Label.preserve_zero
#print axioms TQ9Label.even_slot
#print axioms TQ9Label.no_growth
#print axioms TQ9Label.entry
#print axioms TQ9Label.unit_odd
#print axioms TQ9Label.unit_even
#print axioms TQ9Label.bounded_launch
#print axioms TQ9Label.threshold_guard
