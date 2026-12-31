import Std
namespace E104

-- Objective differences inside one observation cell. Prices are signed tick counts.
theorem common_shift_iff {I H : Type} (ref : I) (p : H → I → Int) (f : I → Int) :
    (∀ h i j, p h i - p h j = f i - f j) ↔
      ∃ c : H → Int, ∀ h i, p h i = f i + c h := by
  constructor
  · intro eq
    refine ⟨fun h => p h ref - f ref, ?_⟩
    intro h i
    have := eq h i ref
    dsimp
    omega
  · rintro ⟨c, eq⟩ h i j
    rw [eq, eq]
    omega

theorem uniform_ranking_iff (x y : Int) :
    (∀ m : Int, (m + x < 0 ↔ m + y < 0)) ↔ x = y := by
  constructor
  · intro h
    have h1 := h (-x)
    have h2 := h (-y)
    omega
  · rintro rfl m
    exact Iff.rfl

-- A certificate for any cycle length. v is a list of destination vertices.
def pathWeight {I : Type} (A : I → I → Int) : I → List I → Int
  | _, [] => 0
  | i, j :: js => A i j + pathWeight A j js

def lastVertex {I : Type} : I → List I → I
  | i, [] => i
  | _, j :: js => lastVertex j js

theorem path_bound {I : Type} (A : I → I → Int) (x : I → Int) (e : Int)
    (feasible : ∀ i j, A i j ≤ e + x i - x j) (i : I) (v : List I) :
    pathWeight A i v ≤ (v.length : Int) * e + x i - x (lastVertex i v) := by
  induction v generalizing i with
  | nil => simp [pathWeight, lastVertex]
  | cons j js ih =>
    have u := feasible i j
    have b := ih j
    simp only [pathWeight, lastVertex, List.length_cons, Int.natCast_add, Int.natCast_one,
               Int.add_mul, Int.one_mul]
    omega

theorem cycle_bound {I : Type} (A : I → I → Int) (x : I → Int) (e : Int)
    (feasible : ∀ i j, A i j ≤ e + x i - x j) (i : I) (v : List I)
    (cycle : lastVertex i v = i) : pathWeight A i v ≤ (v.length : Int) * e := by
  have h := path_bound A x e feasible i v
  rw [cycle] at h
  omega

-- The closed three-decision test. Use a common scale for rational data.
-- Edges a,b,c point 0->1->2->0. Edges d,f,g go in the reverse directions.
theorem three_feasible (a b c d f g e : Int) :
    (∃ x y : Int, a ≤ e + x - y ∧ b ≤ e + y ∧ c ≤ e - x ∧
                   d ≤ e + y - x ∧ f ≤ e - y ∧ g ≤ e + x) ↔
      a+d ≤ 2*e ∧ b+f ≤ 2*e ∧ c+g ≤ 2*e ∧ a+b+c ≤ 3*e ∧ d+f+g ≤ 3*e := by
  constructor
  · rintro ⟨x,y,eq⟩
    omega
  · intro h
    refine ⟨max (g-e) (a+b-2*e), max (b-e) (d+g-2*e), ?_⟩
    omega

theorem prefix_bill (c0 c1 d0 d1 : Int) (a b : Int)
    (h0 : a = c0+d0) (h1 : b = c1+d1) : a+b = (c0+c1)+(d0+d1) := by omega

theorem midpoint_step (n t : Int) :
    (t+1) - (n-t-1) ≤ 0 ↔ 2*(t+1) ≤ n := by omega

-- Original ordered integer projection. Bound inherited arithmetic without assuming a trained model.
theorem feedback_bound (s b j w : Int)
    (hs : -7161 ≤ s ∧ s ≤ 7161) (hb : -14322 ≤ b ∧ b ≤ 14322)
    (hj : -10745 ≤ j ∧ j ≤ 10745) (hw : -21490 ≤ w ∧ w ≤ 21490) :
    -14322 ≤ b + (2*s-b+128)/256 ∧ b + (2*s-b+128)/256 ≤ 14322 ∧
    -21490 ≤ w + (2*j-w+128)/256 ∧ w + (2*j-w+128)/256 ≤ 21490 := by
  omega

#print axioms three_feasible
#print axioms cycle_bound
#print axioms uniform_ranking_iff
#print axioms common_shift_iff
#print axioms feedback_bound
end E104

