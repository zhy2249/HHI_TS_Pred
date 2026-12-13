module
public import TSPred.FirstPassInterval
public import TSPred.ModeSelection
@[expose] public section
namespace TSPred.ParityOrder
open RankBounds

/-- Non-BDPCM TS, conditional on an explicit greater-than-one flag
    having value one. The original magnitude has the SAME mass function
    f when comparing two predictors. Only ranks 2 through 2*n+1 enter.
    This covers finite alphabets with zero padding of the unused tail. -/
def mass (f : Nat → Nat) (p r : Nat) := f (inverse p r)
def even (f : Nat → Nat) (p : Nat) : Nat → Nat
  | 0 => 0
  | i+1 => even f p i + mass f p (2*i+2)
def odd (f : Nat → Nat) (p : Nat) : Nat → Nat
  | 0 => 0
  | i+1 => odd f p i + mass f p (2*i+3)

def decreasing (f : Nat → Nat) := ∀ a b, 1≤a → a≤b → f b≤f a
def convex (f : Nat → Nat) := ∀ i, 1≤i → 2*f (i+1)≤f i+f (i+2)

theorem sameRanks (p r : Nat) : rank p (inverse p r) = r := onto p r

/-- The equality spike can be arbitrarily large at the predictor and
    is invisible after coding gt1=1. A predictor-dependent global mass
    scale cancels from the conditional parity odds as well. -/
def spike (f : Nat → Nat) (p a b x : Nat) :=
  a*f x + if x=max 1 p then b else 0

theorem noSpike (f : Nat → Nat) (p a b r : Nat) (h : 2≤r) :
    mass (spike f p a b) p r = a*mass f p r := by
  unfold spike mass
  have s : inverse p r ≠ max 1 p := by unfold inverse;grind
  simp [s]

/-- Falsifiable implication of the common-shape hypothesis. Magnitudes
    1 and ≥4 are off the equality spike for both predictors 2 and 3. -/
theorem testOffSpike (f : Nat → Nat) (a b c d k : Nat) (h : k≥4) :
    spike f 2 a b 1 * spike f 3 c d k = spike f 3 c d 1 * spike f 2 a b k := by
  unfold spike
  grind

theorem erase (f : Nat → Nat) (p a b n : Nat) :
    even (spike f p a b) p n=a*even f p n ∧ odd (spike f p a b) p n=a*odd f p n := by
  induction n with
  | zero => simp [even,odd]
  | succ n ih =>
    rw [even,even,odd,odd,noSpike f p a b _ (by omega),noSpike f p a b _ (by omega),
        ih.1,ih.2,Nat.mul_add,Nat.mul_add]
    exact ⟨rfl,rfl⟩

/-- Raising the predictor from p to p+1 changes just the mass at
    coded rank p+1 in the explicit parity alphabet. -/
theorem exchange (p r : Nat) (h : 2≤r) :
    inverse (p+1) r=if r=p+1 then p else inverse p r := by
  unfold inverse
  grind

theorem base (f : Nat → Nat) (d : decreasing f) (n : Nat) :
    odd f 2 n ≤ even f 2 n := by
  induction n with
  | zero => simp [even,odd]
  | succ n ih =>
    rw [odd,even]
    exact Nat.add_le_add ih (d _ _ (by unfold inverse; grind) (by unfold inverse; grind))

theorem lift (f : Nat → Nat) (p r : Nat) (h : 3≤r) (d : decreasing f) :
    mass f 2 r ≤ mass f p r := by
  unfold mass
  apply d <;> unfold inverse <;> grind

/-- Charge an even increment to the preceding odd increment. If the
    even rank changes then the preceding odd rank must change too. -/
theorem charge (f : Nat → Nat) (p r : Nat) (h : 3≤r)
    (d : decreasing f) (cv : convex f) :
    mass f p (r+1)+mass f 2 r ≤ mass f 2 (r+1)+mass f p r := by
  by_cases t : r+1≤p
  · have e:=cv (r-1) (by omega)
    rw [show r-1+1=r by omega,show r-1+2=r+1 by omega] at e
    unfold mass
    rw [show inverse p (r+1)=r by unfold inverse; grind,
        show inverse 2 r=r by unfold inverse; grind,
        show inverse 2 (r+1)=r+1 by unfold inverse; grind,
        show inverse p r=r-1 by unfold inverse; grind]
    omega
  · have s : inverse p (r+1)=inverse 2 (r+1) := by unfold inverse;grind
    unfold mass
    rw [s]
    exact Nat.add_le_add_left (lift f p r h d) _

theorem paired (f : Nat → Nat) (p n : Nat) (d : decreasing f) (cv : convex f) :
    even f p (n+1)+odd f 2 n ≤ even f 2 (n+1)+odd f p n := by
  induction n with
  | zero =>
    have le : mass f p 2 ≤ mass f 2 2 := by
      unfold mass
      apply d <;> unfold inverse <;> grind
    simpa only [even,odd,Nat.mul_zero,Nat.zero_add,Nat.add_zero] using le
  | succ n ih =>
    conv => lhs; rw [even,odd]
    conv => rhs; rw [even,odd]
    have e:=charge f p (2*n+3) (by omega) d cv
    rw [show 2*(n+1)+2=2*n+3+1 by omega]
    omega

theorem oddLarger (f : Nat → Nat) (p n : Nat) (d : decreasing f) :
    odd f 2 n≤odd f p n := by
  induction n with
  | zero => simp [odd]
  | succ n ih =>
    rw [odd,odd]
    exact Nat.add_le_add ih (lift f p _ (by omega) d)

/-- P=2 minimizes the odds of an odd rank under the specified law.
    Cross multiplication covers a zero-mass parity group as well. -/
theorem valley (f : Nat → Nat) (p n : Nat) (d : decreasing f) (cv : convex f) :
    odd f 2 n * even f p n ≤ odd f p n * even f 2 n := by
  have h : even f p n + odd f 2 n ≤ even f 2 n + odd f p n := by
    cases n with
    | zero => simp [odd,even]
    | succ n =>
      have e:=paired f p n d cv
      have u:=lift f p (2*n+3) (by omega) d
      rw [odd,odd]
      omega
  have l:=oddLarger f p n d
  have s:=base f d n
  let u:=odd f p n-odd f 2 n
  have a:=Nat.mul_le_mul_left (odd f 2 n) (show even f p n≤even f 2 n+u by unfold u;omega)
  have b:=Nat.mul_le_mul_right u s
  rw [Nat.mul_add] at a
  rw [show odd f p n=odd f 2 n+u by unfold u;omega,Nat.add_mul,Nat.mul_comm u]
  omega

/-- Flat head and a sudden cutoff. Monotonicity alone does not imply
    the parity order, even though the same mass applies at both p. -/
def cliff (i : Nat) := if i≤3 then 2 else 0
theorem cliffDecreases : decreasing cliff := by unfold decreasing cliff;intros;grind
theorem cliffReverses : odd cliff 2 2 * even cliff 4 2 > odd cliff 4 2 * even cliff 2 2 := by decide

def best (fees : Nat→ModeSelection.Fee) (nz no : Nat) :=
  ModeSelection.scan (fun j=>ModeSelection.risk no nz (fees j)) 511

theorem fixedMinimum (fees : Nat→ModeSelection.Fee) (nz no j : Nat) (h : j<512) :
    ModeSelection.risk no nz (fees (best fees nz no)) ≤
    ModeSelection.risk no nz (fees j) :=
  (ModeSelection.minimum (fun k=>ModeSelection.risk no nz (fees k)) 511).2 j (by omega)

end TSPred.ParityOrder
