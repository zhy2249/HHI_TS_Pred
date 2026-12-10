module
public import TSPred.ShadowJ
import Mathlib.Tactic.Linarith

@[expose] public section
namespace TSPred.R18.OfferSet

/-- Nonnegative binary64 score bits and the role in the shared syntax.
    Role 0 designates retaining the actual incumbent. -/
structure Entry where
  role : Nat
  bits : UInt64
deriving DecidableEq, Inhabited

def keep (a b : Entry) := if b.bits.toNat < a.bits.toNat then b else a

def pick (first : Entry) (xs : List Entry) := xs.foldl keep first

theorem first_or_offered (first : Entry) (xs : List Entry) :
    pick first xs = first ∨ pick first xs ∈ xs := by
  induction xs generalizing first with
  | nil => simp [pick]
  | cons b xs ih =>
    change pick (keep first b) xs = first ∨ pick (keep first b) xs ∈ b :: xs
    rcases ih (keep first b) with e | h
    · rw [e]
      unfold keep
      split <;> simp
    · exact Or.inr (List.mem_cons_of_mem _ h)

theorem below_first (first : Entry) (xs : List Entry) :
    (pick first xs).bits.toNat ≤ first.bits.toNat := by
  induction xs generalizing first with
  | nil => simp [pick]
  | cons b xs ih =>
    apply le_trans (ih (keep first b))
    unfold keep
    split <;> omega

theorem below_offered (first : Entry) (xs : List Entry) (b : Entry) (h : b ∈ xs) :
    (pick first xs).bits.toNat ≤ b.bits.toNat := by
  induction xs generalizing first with
  | nil => simp at h
  | cons a xs ih =>
    rcases List.mem_cons.mp h with e|h
    · subst b
      apply le_trans (below_first (keep first a) xs)
      unfold keep
      split <;> omega
    · exact ih (keep first a) h

theorem tie_stays (a b : Entry) (h : a.bits=b.bits) : keep a b=a := by
  simp [keep,h]

/-- The integer mask is shared by all local comparisons. Test A, B, C
    in that order; an equal price never replaces an earlier choice. -/
def observe (p a b c d : UInt64) (mask : Nat) : Nat × UInt64 :=
  let initial : Entry := ⟨0,if a.toNat < p.toNat then a else p⟩
  let options : List Entry := [⟨1,b⟩,⟨2,c⟩,⟨3,d⟩]
  let result := pick initial (options.filter fun x => mask.testBit (x.role-1))
  (result.role, (Float.ofBits initial.bits - Float.ofBits result.bits).toBits)

/-- Exact expressions on the native, already rounded, finite local scores.
    Numeric subtraction in the executable witness uses binary64 above. -/
def floorCost (incumbent : ℝ) : List ℝ → ℝ
  | [] => incumbent
  | x::xs => min x (floorCost incumbent xs)

def benefit (c : ℝ) (xs : List ℝ) := c-floorCost c xs

theorem append_floor (c : ℝ) (xs ys : List ℝ) :
    floorCost c (xs++ys) = min (floorCost c xs) (floorCost c ys) := by
  induction xs with
  | nil =>
    have h : floorCost c ys ≤ c := by
      induction ys with
      | nil => simp [floorCost]
      | cons a ys ih => exact le_trans (min_le_right _ _) ih
    simp [floorCost,min_eq_right h]
  | cons a xs ih => simp only [List.cons_append,floorCost,ih,min_assoc]

theorem marginal (c b : ℝ) (xs : List ℝ) :
    benefit c (b::xs) - benefit c xs = max 0 (floorCost c xs-b) := by
  simp only [benefit,floorCost]
  rcases le_total b (floorCost c xs) with h|h
  · rw [min_eq_left h,max_eq_right (sub_nonneg.mpr h)]
    linarith
  · rw [min_eq_right h,max_eq_left (sub_nonpos.mpr h)]
    linarith

theorem diminishing (c b : ℝ) (xs ys : List ℝ) :
    benefit c (b::(xs++ys)) - benefit c (xs++ys) ≤ benefit c (b::xs) - benefit c xs := by
  rw [marginal,marginal,append_floor]
  exact max_le_max le_rfl (sub_le_sub (min_le_left _ _) le_rfl)

theorem fixed_prior (p a b : ℝ) :
    benefit (min p a) [b] = max 0 (min p a - b) := by
  simpa [benefit,floorCost] using marginal (min p a) b []

theorem repeated (c b : ℝ) (xs : List ℝ) (h : b ∈ xs) :
    benefit c (b::xs) = benefit c xs := by
  have bound : floorCost c xs ≤ b := by
    induction xs with
    | nil => simp at h
    | cons a xs ih =>
      rcases List.mem_cons.mp h with h|h
      · subst b
        exact min_le_left _ _
      · exact le_trans (min_le_right _ _) (ih h)
  simp only [benefit,floorCost,min_eq_right bound]

/-- For any two pools, summing the pointwise better reduction dominates
    choosing a single pool after looking at the whole stratum. -/
theorem group_floor (xs : List (ℝ × ℝ)) :
    max (xs.map Prod.fst).sum (xs.map Prod.snd).sum ≤
    (xs.map (fun x => max x.1 x.2)).sum := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    simp only [List.map_cons,List.sum_cons]
    obtain ⟨l,r⟩ := max_le_iff.mp ih
    exact max_le (add_le_add (le_max_left _ _) l) (add_le_add (le_max_right _ _) r)

end TSPred.R18.OfferSet
