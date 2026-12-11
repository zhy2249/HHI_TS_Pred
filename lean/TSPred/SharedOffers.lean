module
public import TSPred.OfferSet
@[expose] public section
namespace TSPred.R19
open R18.OfferSet

/-- Signed planes are in raster order. All candidates have the same original
    component, reconstruction flags, geometry, CABAC entry and source samples. -/
abbrev Plane := List Int
structure Offer where
  role : Nat
  plane : Plane
deriving DecidableEq, Inhabited

def entries (price : Plane → UInt64) (offers : List Offer) : List Entry :=
  offers.map (fun x => ⟨x.role,price x.plane⟩)

/-- Preserve the first role that generates each plane, including Current. -/
def unique (seen : List Plane) : List Offer → List Offer
  | [] => []
  | x::xs => if x.plane ∈ seen then unique seen xs else x :: unique (x.plane::seen) xs

private theorem step_bound (a b : Entry) : (keep a b).bits.toNat ≤ a.bits.toNat ∧
    (keep a b).bits.toNat ≤ b.bits.toNat := by
  unfold keep
  split <;> omega

/-- If the incumbent already covers the cost of each seen plane, dropping
    repeated planes preserves both the winning role and every score bit. -/
theorem same_winner (price : Plane → UInt64) (xs : List Offer) (seen : List Plane) (a : Entry)
    (covered : ∀ z ∈ seen, a.bits.toNat ≤ (price z).toNat) :
    pick a (entries price (unique seen xs)) = pick a (entries price xs) := by
  induction xs generalizing seen a with
  | nil => simp [unique,entries,pick]
  | cons x xs ih =>
    let b : Entry := ⟨x.role,price x.plane⟩
    have cons_rule (r : Entry) (ys : List Offer) :
        pick r (entries price (x::ys)) = pick (keep r b) (entries price ys) := rfl
    by_cases h : x.plane ∈ seen
    · have no : ¬ b.bits.toNat < a.bits.toNat := not_lt.mpr (covered _ h)
      rw [unique,ite_eq_left h,cons_rule,show keep a b = a by simp [keep,no]]
      exact ih _ _ covered
    · rw [unique,ite_eq_right h,cons_rule,cons_rule]
      apply ih
      intro p hp
      rcases List.mem_cons.mp hp with e|old
      · subst p
        exact (step_bound a b).2
      · exact le_trans (step_bound a b).1 (covered p old)

def initial (prior original : UInt64) : Entry :=
  ⟨0,if original.toNat < prior.toNat then original else prior⟩

theorem initial_cost (p a : UInt64) : (initial p a).bits.toNat = min p.toNat a.toNat := by
  unfold initial
  split <;> simp <;> omega

def choose (price : Plane → UInt64) (prior : UInt64) (original : Plane) (xs : List Offer) :=
  pick (initial prior (price original)) (entries price (unique [original] xs))

theorem shared_choice (price : Plane → UInt64) (p : UInt64) (q : Plane) (xs : List Offer) :
    choose price p q xs = pick (initial p (price q)) (entries price xs) := by
  apply same_winner
  intro z h
  have e : z=q := by simpa using h
  rw [e,initial_cost]
  exact min_le_right _ _

theorem protects_incumbent (price : Plane → UInt64) (p : UInt64) (q : Plane) (xs : List Offer) :
    (choose price p q xs).bits.toNat ≤ min p.toNat (price q).toNat := by
  rw [shared_choice,← initial_cost]
  exact below_first _ _

theorem bounded_by_candidate (price : Plane → UInt64) (p : UInt64) (q : Plane) (xs : List Offer)
    (x : Offer) (hx : x ∈ xs) : (choose price p q xs).bits.toNat ≤ (price x.plane).toNat := by
  rw [shared_choice]
  exact below_offered _ _ ⟨x.role,price x.plane⟩ (List.mem_map.mpr ⟨x,hx,rfl⟩)

end TSPred.R19
