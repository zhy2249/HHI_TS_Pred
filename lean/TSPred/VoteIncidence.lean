module
public import TSPred.EdgeSurplus
@[expose] public section
namespace TSPred.VoteIncidence
open BracketOdds
open SilentTrials (far zero)

/-- Only two actual sides and a unanimous native context. The
    first component represents alignment of the *new* evidence with
    skip (0) or non-skip (1). The second index is the excess count. -/
def key (l t : Int) (k : Nat) : Option (Nat × Nat) :=
  if l<0 ∨ t<0 ∨ k>zero l t then none else
  let f:=far l+far t
  if k=0 ∧ f>0 then some (0,f-1)
  else if k=2 ∧ f<2 then some (1,1-f)
  else none

theorem domain (l t : Int) (k s i : Nat) (ok : key l t k=some (s,i)) :
    s≤1 ∧ i≤1 ∧ 0≤l ∧ 0≤t ∧
    ((s=0 ∧ k=0 ∧ far l+far t=i+1) ∨
     (s=1 ∧ k=2 ∧ zero l t=2 ∧ 2=far l+far t+(i+1))) := by
  have h:=SilentTrials.bounded l t 0
  have n : zero l t ≤ 2 := by
    unfold SilentTrials.excess SilentTrials.trials at h
    omega
  simp only [key] at ok
  split at ok
  · contradiction
  split at ok
  · simp only [Option.some.injEq,Prod.mk.injEq] at ok
    omega
  split at ok
  · simp only [Option.some.injEq,Prod.mk.injEq] at ok
    omega
  contradiction

/-- The two-vote conditional probability given at least one vote
    under a common Bernoulli success rate a/d is a/(2d-a).
    Zero denominators are interpreted only by cross multiplication. -/
def single (a d : Int) := 2*a*(d-a)
def double (a : Int) := a*a

theorem truncated (a d : Int) :
    double a*(2*d-a) = a*(single a d+double a) := by
  unfold double single
  grind

theorem odds (a b d : Int) :
    double a*single b d*((d-a)*b)=double b*single a d*(a*(d-b)) := by
  unfold double single
  grind

/-- Unnormalized, reflected discordant masses for one and two votes.
    Incidence is the odds correction common to any vote. Shape
    reweights the number conditional on one or more. -/
structure Pair where
  once : Mass := seed
  twice : Mass := seed
  deriving Inhabited

def inc (p : Pair) : Mass := ⟨p.once.up+p.twice.up,p.once.down+p.twice.down⟩
def part (p : Pair) (i : Nat) := if i=0 then p.once else p.twice
def shape (p : Pair) (i : Nat) : Mass :=
  let m:=part p i
  let c:=inc p
  ⟨m.up*c.down,m.down*c.up⟩

theorem factor (p : Pair) (i : Nat) :
    (shape p i).up*(inc p).up*(part p i).down=
    (shape p i).down*(inc p).down*(part p i).up := by
  simp only [shape]
  ac_rfl

theorem centered (p : Pair) :
    (shape p 0).up + (shape p 1).up=(shape p 0).down+(shape p 1).down := by
  simp [shape,inc,part]
  grind

theorem order (p : Pair) (h : p.once.up*p.twice.down≤p.twice.up*p.once.down) :
    (shape p 0).up ≤ (shape p 0).down ∧ (shape p 1).down ≤ (shape p 1).up := by
  simp [shape,inc,part]
  grind

def add (p : Pair) (s i j : Nat) (y : Bool) : Pair :=
  let a:=EdgeEvidence.accumulate (part p i) (if s=0 then 1 else -1) j y
  if i=0 then {p with once:=a} else {p with twice:=a}

def adjust (m : Mass) (s j : Nat) := if s=0 then tilt m j else tilt ⟨m.down,m.up⟩ j

theorem valid (m : Mass) (s j : Nat) (hj : j<512)
    (lo : 0<m.up ∧ 0<m.down) (hi : m.up<2^40 ∧ m.down<2^40) :
    let p : Mass:=if s=0 then m else ⟨m.down,m.up⟩
    adjust m s j < 512 ∧ 512*yes p j<2^64 ∧ total p j<2^64 := by
  simp only [adjust]
  split
  · exact ⟨row_valid _ _ hj lo.2,wide _ _ hj hi.1 hi.2⟩
  · exact ⟨row_valid _ _ hj lo.1,wide _ _ hj hi.2 hi.1⟩

end TSPred.VoteIncidence
