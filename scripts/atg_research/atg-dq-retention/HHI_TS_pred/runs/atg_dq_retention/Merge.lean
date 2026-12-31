import Std
namespace Merge
abbrev State := Bool × Bool
def step (s : State) (p : Bool) : State := (xor s.2 p, s.1)
def triple (s : State) (h m l : Bool) := step (step (step s h) m) l

theorem sharedExit (s : State) (h m l : Bool) :
    triple s h m l = triple s (!h) m (!l) := by
  rcases s with ⟨a,b⟩
  cases a <;> cases b <;> cases h <;> cases m <;> cases l <;> decide
theorem oppositeInner (s : State) (h : Bool) :
    (step s h).1 != (step s (!h)).1 := by
  rcases s with ⟨a,b⟩
  cases a <;> cases b <;> cases h <;> decide
theorem safe (old a b cap : Int) (approx : old ≥ cap) (bound : b - a ≥ -cap) :
    old + b ≥ a := by omega
theorem ranking (ref surv merge response : Int) :
  ref-response = (ref-surv)+(surv-merge)+(merge-response) := by omega
end Merge
