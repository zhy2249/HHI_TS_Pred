module
public import TSPred.ModeSelection
@[expose] public section
namespace TSPred.RootSupport

/-- A current nonzero coefficient satisfies a nonempty root immediately.
    If the current component is zero, s/d is the conditional chance that
    every component still unread will also be zero. No independence of
    components is needed. All masses precede conditioning on nonemptiness. -/
def yes (a d : Nat) := a*d
def no (requireHit : Bool) (b s d : Nat) := if requireHit then b*(d-s) else b*d

theorem normalizer (a b s d : Nat) (h : s≤d) :
    yes a d + no true b s d + b*s = (a+b)*d := by
  simp only [yes,no,↓reduceIte,Nat.add_mul]
  rw [Nat.add_assoc,← Nat.mul_add,Nat.sub_add_cancel h]

theorem forced (b d : Nat) : no true b d d = 0 := by simp [no]

theorem selection (a b d s : Nat) :
    a * no true b s d ≤ yes a d * b := by
  simp only [no,yes,↓reduceIte]
  rw [← Nat.mul_assoc,Nat.mul_right_comm a d b]
  exact Nat.mul_le_mul_left _ (Nat.sub_le _ _)

/-- Testable condition for transferring the ordering to an unconstrained
    population (x,z). It can fail because intra and inter compete in RDO. -/
theorem transfer (a b x z s d : Nat) :
    yes a d * z ≥ x * no true b s d ↔ a*z*d ≥ x*b*(d-s) := by
  simp only [yes,no,↓reduceIte]
  rw [Nat.mul_right_comm a d z,Nat.mul_assoc x b]

theorem reversal : yes 1 2 * 1 < 1 * no true 3 1 2 := by decide

structure Input where
  c : Nat
  depth : Nat
  w : Nat
  h : Nat
  limit : Nat
  enabled : Bool
  sbt : Bool
  bdpcm : Bool
  intra : Bool
  sliceI : Bool
  prior : Bool
  deriving Repr

/-- Explicit CBF bins only. Chroma order is Cb, Cr, then Y.
    Prior is false for Cb, the Cb flag for Cr, and the OR of Cb,Cr for Y.
    Neither the actual TS choice nor a later chroma joint flag is known. -/
def eligible (x : Input) :=
  !x.sliceI && x.depth==0 && x.enabled && !x.sbt && !x.bdpcm &&
  decide (x.w≤2^x.limit) && decide (x.h≤2^x.limit)

def forcedY (x : Input) := x.c==0 && x.depth==0 && !x.intra && !x.prior
def family (x : Input) : Nat := if x.intra then 0 else 1
def stage (x : Input) : Nat :=
  if !eligible x then 0
  else if x.c=0 then if x.prior then 2 else 1
  else if x.c=1 then 3
  else if x.prior then 5 else 4

def needsHit (x : Input) := eligible x && !x.intra && !x.prior

theorem domain (x : Input) : stage x ≤ 5 ∧ family x ≤ 1 := by
  unfold stage family
  grind

theorem pending (x : Input) (live : forcedY x=false)
    (cb : x.c=1 → x.prior=false) :
    needsHit x=true ↔ family x=1 ∧ (stage x=3 ∨ stage x=4) := by
  simp only [needsHit, forcedY, stage, family] at *
  have top : eligible x=true → x.depth=0 := by simp [eligible]; grind
  grind

theorem noInterFirstY (x : Input) (live : forcedY x=false) :
    family x=1 → stage x≠1 := by
  have top : eligible x=true → x.depth=0 := by simp [eligible]; grind
  unfold family stage
  unfold forcedY at live
  grind

end TSPred.RootSupport
