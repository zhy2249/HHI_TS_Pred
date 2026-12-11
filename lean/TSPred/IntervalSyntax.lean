module
public import TSPred.IntervalRank

/-! Native TSRC group budget and residue syntax. The unchanged integer budget
    and splitting functions are reused from the audited R16 Supported model. -/
@[expose] public section
namespace TSPred.IntervalSyntax
open TSPred.IntervalRank

def initialBudget (w h : Nat) := (w * h * 7) / 4

def passOneBins (m : Nat) (last seen : Bool) :=
  (if seen || !last then 1 else 0) + (if m = 0 then 0 else 2 + (if m > 1 then 1 else 0))

theorem pass_one_fits (m b : Nat) (last seen : Bool) (h : 4 ≤ b) :
    passOneBins m last seen ≤ b := by
  unfold passOneBins
  split <;> split <;> (try split) <;> omega

/-- Number of visited sites and residual regular-bin budget after each native pass.
    The coefficient-group flag itself does not debit remRegBins. -/
def passOne : List Nat → Nat → Bool → Nat × Nat
  | [], b, _ => (0,b)
  | m :: tail, b, seen =>
    if b < 4 then (0,b) else
      let after := b - passOneBins m tail.isEmpty seen
      let (n, left) := passOne tail after (seen || m != 0)
      (n+1,left)

def passTwo : List Nat → Nat → Nat × Nat
  | [], b => (0,b)
  | m :: tail, b =>
    if b < 4 then (0,b) else
      let (n, left) := passTwo tail (b - min 4 (m/2))
      (n+1,left)

theorem pass_one_budget (ms : List Nat) (b : Nat) (seen : Bool) : (passOne ms b seen).2 ≤ b := by
  induction ms generalizing b seen with
  | nil => simp [passOne]
  | cons m tail ih =>
    simp only [passOne]
    split
    · simp
    · exact Nat.le_trans (ih ..) (Nat.sub_le ..)

theorem pass_two_budget (ms : List Nat) (b : Nat) : (passTwo ms b).2 ≤ b := by
  induction ms generalizing b with
  | nil => simp [passTwo]
  | cons m tail ih =>
    simp only [passTwo]
    split
    · simp
    · exact Nat.le_trans (ih ..) (Nat.sub_le ..)

/-- -1 designates a nonsignificant group; other entries are the three native cutoffs. -/
def groupPlan (mapped : List Nat) (b : Nat) : List Int × Nat :=
  if mapped.all (· == 0) then (List.replicate mapped.length (-1), b) else
    let (p1, b1) := passOne mapped b false
    let (p2, b2) := passTwo mapped b1
    ((List.range mapped.length).map (fun i => if i < p2 then 10 else if i < p1 then 2 else 0), b2)

theorem group_budget (mapped : List Nat) (b : Nat) : (groupPlan mapped b).2 ≤ b := by
  dsimp only [groupPlan]
  split
  · exact Nat.le_refl _
  · exact Nat.le_trans (pass_two_budget ..) (pass_one_budget ..)


def splitMagnitude (m cutoff : Nat) : Nat × Option Nat :=
  if cutoff = 0 then (0, some m)
  else if m < cutoff then (m, none)
  else (cutoff + (m-cutoff)%2, some ((m-cutoff)/2))

def joinMagnitude (parts : Nat × Option Nat) (cutoff : Nat) : Nat :=
  parts.1 + (if cutoff = 0 then 1 else 2) * parts.2.getD 0

theorem join_split (m c : Nat) : joinMagnitude (splitMagnitude m c) c = m := by
  by_cases h : c = 0
  · simp [splitMagnitude, joinMagnitude, h]
  · by_cases h' : m < c
    · simp [splitMagnitude, joinMagnitude, h, h']
    · simp [splitMagnitude, joinMagnitude, h, h']
      omega


/-- A real positive coefficient uses the regular rank only in the part of the
    group covered by pass one. BDPCM is excluded by the SPS/TU scope. -/
def wireRank (l u a cut : Nat) :=
  if cut = 0 then a else encode 32767 l u a

def restore (l u cut : Nat) (parts : Nat × Option Nat) :=
  let r := joinMagnitude parts cut
  if cut = 0 then r else decode 32767 l u r

theorem restore_fields (l u a cut : Nat) :
    restore l u cut (splitMagnitude (wireRank l u a cut) cut) = a := by
  by_cases zero : cut = 0 <;> simp [restore,wireRank,join_split,zero,roundtrip (by decide : 0 < 32767)]

end TSPred.IntervalSyntax
