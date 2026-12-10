module
public import TSPred.Lattice

@[expose] public section
namespace TSPred.R18.Frontier

/-- Signed changes in the two terms of the frozen integer objective. -/
structure Delta where
  d : Int
  r : Int
deriving DecidableEq, Inhabited, Repr

def plus (x y : Delta) : Delta := ⟨x.d+y.d,x.r+y.r⟩
def weak (x y : Delta) : Prop := x.d ≤ y.d ∧ x.r ≤ y.r
instance (x y : Delta) : Decidable (weak x y) := by unfold weak; infer_instance

private theorem trans {x y z : Delta} (a : weak x y) (b : weak y z) : weak x z :=
  ⟨le_trans a.1 b.1,le_trans a.2 b.2⟩

def push (x : Delta) (xs : List Delta) :=
  if xs.any (fun y => decide (weak y x)) then xs
  else x :: xs.filter (fun y => decide (¬weak x y))

private theorem push_sound (x z : Delta) (xs : List Delta) (h : z ∈ push x xs) :
    z = x ∨ z ∈ xs := by
  unfold push at h
  split at h
  · exact Or.inr h
  · simp only [List.mem_cons,List.mem_filter] at h
    exact h.imp_right And.left

private theorem push_covers (x z : Delta) (xs : List Delta) (hz : z = x ∨ z ∈ xs) :
    ∃ y ∈ push x xs, weak y z := by
  unfold push
  split
  · rename_i hit
    rcases hz with rfl | hz
    · simpa [List.any_eq_true] using hit
    · exact ⟨z,hz,le_rfl,le_rfl⟩
  · by_cases le : weak x z
    · exact ⟨x,by simp,le⟩
    · have mem := hz.resolve_left (by intro e; subst z; exact le ⟨le_rfl,le_rfl⟩)
      exact ⟨z,by simp [mem,le],le_rfl,le_rfl⟩

def prune : List Delta → List Delta
  | [] => []
  | x::xs => push x (prune xs)

theorem prune_sound (xs : List Delta) (z : Delta) (h : z ∈ prune xs) : z ∈ xs := by
  induction xs with
  | nil => simp [prune] at h
  | cons x xs ih =>
    exact List.mem_cons.mpr ((push_sound x z (prune xs) h).imp_right ih)

theorem prune_covers (xs : List Delta) (z : Delta) (h : z ∈ xs) :
    ∃ y ∈ prune xs, weak y z := by
  induction xs with
  | nil => simp at h
  | cons x xs ih =>
    rcases List.mem_cons.mp h with e | h
    · exact push_covers x z (prune xs) (Or.inl e)
    · obtain ⟨a,ha,le⟩ := ih h
      obtain ⟨b,hb,earlier⟩ := push_covers x a (prune xs) (Or.inr ha)
      exact ⟨b,hb,trans earlier le⟩

def extend (xs ys : List Delta) := xs.flatMap (fun x => ys.map (plus x))

def allPaths : List (List Delta) → List Delta
  | [] => [⟨0,0⟩]
  | x::xs => extend x (allPaths xs)

def solve : List (List Delta) → List Delta
  | [] => [⟨0,0⟩]
  | x::xs => prune (extend x (solve xs))

/-- Every retained pair is attainable. Every deleted pair can be replaced
    by a retained one under the same remaining choices. -/
theorem equivalent_limits (xs : List (List Delta)) :
    (∀ z ∈ solve xs, z ∈ allPaths xs) ∧
    (∀ z ∈ allPaths xs, ∃ y ∈ solve xs, weak y z) := by
  induction xs with
  | nil =>
    exact ⟨fun _ h => h,fun z h => ⟨z,h,le_rfl,le_rfl⟩⟩
  | cons x xs ih =>
    constructor
    · intro z hz
      have j := prune_sound (extend x (solve xs)) z hz
      obtain ⟨a,ha,h⟩ := List.mem_flatMap.mp j
      obtain ⟨b,hb,rfl⟩ := List.mem_map.mp h
      exact List.mem_flatMap.mpr ⟨a,ha,List.mem_map.mpr ⟨b,ih.1 b hb,rfl⟩⟩
    · intro z hz
      obtain ⟨a,ha,h⟩ := List.mem_flatMap.mp (show z ∈ extend x (allPaths xs) from hz)
      obtain ⟨b,hb,rfl⟩ := List.mem_map.mp h
      obtain ⟨c,hc,le⟩ := ih.2 b hb
      have mem : plus a c ∈ extend x (solve xs) :=
        List.mem_flatMap.mpr ⟨a,ha,List.mem_map.mpr ⟨c,hc,rfl⟩⟩
      obtain ⟨p,hp,lo⟩ := prune_covers _ _ mem
      exact ⟨p,hp,trans lo ⟨Int.add_le_add_left le.1 _,Int.add_le_add_left le.2 _⟩⟩

def under (d r j : Int) (z : Delta) := z.d ≤ d ∧ z.r ≤ r ∧ z.d+z.r ≤ j

/-- In particular take d=r=0 and vary j: attainable costs below every
    threshold agree, so the constrained minimum is preserved exactly. -/
theorem exact_budget (xs : List (List Delta)) (d r j : Int) :
    (∃ z ∈ solve xs, under d r j z) ↔ (∃ z ∈ allPaths xs, under d r j z) := by
  obtain ⟨sub,covers⟩ := equivalent_limits xs
  constructor
  · rintro ⟨z,hz,h⟩
    exact ⟨z,sub _ hz,h⟩
  · rintro ⟨z,hz,h⟩
    obtain ⟨p,hp,le⟩ := covers _ hz
    refine ⟨p,hp,?_⟩
    unfold weak at le
    unfold under at *
    omega

end TSPred.R18.Frontier
