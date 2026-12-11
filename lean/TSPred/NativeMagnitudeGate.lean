module
public import TSPred.IntervalSyntax
@[expose] public section
namespace TSPred.NativeMagnitudeGate

def rank (p a : Nat) :=
  if a=0 then 0 else if a=p then 1 else if a<p then a+1 else a

def inverse (p r : Nat) :=
  if r=0 then 0 else if r=1 ∧ 0<p then p else r-(if r≤p then 1 else 0)

def native (left above : Int) := max left.natAbs above.natAbs

/-- The native TS RDOQ upper candidate is permitted if its actual coded
    positive magnitude is the unique first rank. This includes p=0. -/
theorem upper_gate (p a : Nat) : rank p a=1 ↔ a=max 1 p := by
  grind [rank]

theorem decode_encode (p a : Nat) : inverse p (rank p a)=a := by
  grind [rank,inverse]

theorem encode_decode (p r : Nat) : rank p (inverse p r)=r := by
  grind [rank,inverse]

/-- Negative explicit predictions have the native sentinel interpretation in
    deriveModCoeff and decDeriveModCoeff. -/
def resolved (prediction left above : Int) :=
  if prediction<0 then native left above else prediction.toNat

theorem fallback (left above : Int) : resolved (-1) left above=native left above := rfl

end TSPred.NativeMagnitudeGate
