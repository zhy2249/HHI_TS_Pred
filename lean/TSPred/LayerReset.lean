module
public import TSPred.BracketBudget
@[expose] public section
namespace TSPred.LayerReset
open BracketBudget

/-- One gate per layer id, temporal id, RASL flag and correction sign.
    A state belongs to one codec instance. A segment starts anew at a
    type-zero temporal picture, a random access header, an STSA point
    or a switch out of the adaptive profile. -/
structure Key where
  layer : Nat
  tid : Nat
  leading : Bool
  up : Bool
  deriving DecidableEq, Inhabited

structure Header where
  layer : Nat
  tid : Nat
  leading : Bool
  active : Bool
  rap : Bool
  stsa : Bool
  deriving Inhabited

abbrev State := Key → Int
def empty : State := fun _ => initial
def here (h : Header) (d : Bool) : Key := ⟨h.layer,h.tid,h.leading,d⟩
def resets (h : Header) := h.tid==0 || h.rap || h.stsa || !h.active

def enter (h : Header) (s : State) : State := fun k =>
  if resets h ∧ h.layer=k.layer ∧ h.tid≤k.tid then initial else s k

def emit (h : Header) (s : State) (up : Bool) (base full : Nat) : State := fun k =>
  if h.active ∧ here h up=k then CausalGate.advance (s k) base full else s k

theorem localReset (h : Header) (s : State) (d : Bool) (reset : resets h) :
    enter h s (here h d)=initial := by simp [enter,reset,here]

theorem lowerUnaffected (h : Header) (s : State) (k : Key) (d : Bool) (a b : Nat)
    (low : k.tid<h.tid) :
    emit h (enter h s) d a b k=s k := by
  have neq : here h d≠k := by
    intro e
    have heq : h.tid=k.tid:=congrArg Key.tid e
    omega
  simp [emit,enter,neq,Nat.not_le.mpr low]

theorem layerSeparate (h : Header) (s : State) (k : Key) (d : Bool) (a b : Nat)
    (layer : h.layer≠k.layer) : emit h (enter h s) d a b k=s k := by
  have neq : here h d≠k := by intro e; exact layer (congrArg Key.layer e)
  simp [emit,enter,neq,layer]

theorem independentOfLeading (h : Header) (s : State) (k : Key) (d : Bool) (a b : Nat)
    (other : h.leading≠k.leading) (sameSegment : resets h=false) :
    emit h (enter h s) d a b k=s k := by
  have neq : here h d≠k := by intro e;exact other (congrArg Key.leading e)
  simp [emit,enter,neq,sameSegment]

theorem cleared (h : Header) (s t : State) (k : Key) (reset : resets h)
    (layer : h.layer=k.layer) (upper : h.tid≤k.tid) : enter h s k=enter h t k := by
  simp [enter,reset,layer,upper]

theorem bounded (s : State) (h : Header) (k : Key) (d : Bool) (a b : Nat)
    (ok : -(2^63)≤s k ∧ s k<2^63) :
    -(2^63)≤emit h (enter h s) d a b k ∧ emit h (enter h s) d a b k<2^63 := by
  unfold emit
  split
  · exact CausalGate.saturated _ _ _
  · unfold enter
    split
    · decide
    · exact ok

/-- An observed up-correction does not alter the down-correction state
    and conversely. -/
theorem oneSign (s : State) (h : Header) (d : Bool) (a b : Nat) :
    emit h s d a b (here h (!d))=s (here h (!d)) := by
  cases d <;> simp [emit,here]

end TSPred.LayerReset
