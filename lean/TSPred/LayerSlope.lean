module
public import TSPred.SequentialDensity
@[expose] public section
namespace TSPred.LayerSlope
open SequentialDensity PrefixInnovation

/-- The frozen RA layout uses one leading IDR and GOP length 32. The
    event reader enforces picture order. Key is not computed from QP. -/
def key (poc layer : Nat) := ((poc-1)/32,layer)
abbrev Model := Nat × Nat → Stats
def zero : Model := fun _ => {}

def add (x y : Stats) : Stats := ⟨x.u+y.u,x.v+y.v⟩
def write (model : Model) (i : Nat × Nat) (delta : Stats) : Model :=
  fun j => if i=j then add (model i) delta else model j

theorem other (m : Model) (i j : Nat×Nat) (d : Stats) (h : i≠j) :
    write m i d j=m j := by simp [write,h]

theorem projected (m : Model) (i : Nat×Nat) (d : Stats) :
    write m i d i=add (m i) d := by simp [write]

theorem separate (m : Model) (i j : Nat×Nat) (a b : Stats) (h : i≠j) :
    write (write m i a) j b=write (write m j b) i a := by
  funext k
  simp only [write]
  split <;> split <;> grind

theorem separation (p q l r : Nat) (hp : 1≤p ∧ p≤32) (hq : 33≤q ∧ q≤65) :
    key p l≠key q r := by simp [key];omega

theorem temporal (p q l r : Nat) (different : l≠r) :
    key p l≠key q r := by simp [key,different]

/-- Batched online update. Every output for a picture uses the same
    pre-picture slope. Only the state for later pictures sees this delta. -/
def coefficient (t : Int) (x : Stats) := slope t x 0 0

theorem optimumPrior (t : Int) (x : Stats) (p : 0<t+x.v) (k : Int) :
    objective x.u (t+x.v) (coefficient t x) ≤ objective x.u (t+x.v) k := by
  have h:=integerMinimum t 0 0 x (by simp [curvature,p]) k
  simpa [coefficient,curvature] using h

/-- Each available cumulative statistic contributes only once. -/
theorem accounting (x : Stats) (s : Int) (e : Event) :
    update x s e=add x (update {} s e) := by simp [update,add]

theorem radius (x : Stats) (t : Int) (h : 0<t+x.v) :
    let k:=coefficient t x
    (-(t+x.v) ≤ 2*((t+x.v)*k-M*x.u) ∧ 2*((t+x.v)*k-M*x.u) ≤ t+x.v) := by
  have ok:=certified t 0 0 x (by simp [curvature,h])
  simp only [certificate,curvature,Int.zero_mul,Int.add_zero] at ok
  unfold coefficient
  grind

end TSPred.LayerSlope
