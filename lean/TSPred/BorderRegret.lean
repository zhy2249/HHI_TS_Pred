module
public import TSPred.ForcedBreak
@[expose] public section
namespace TSPred.BorderRegret

/-- Cost is 1024 times a Q15 mean at an integer probability numerator.
    The competing rows are exactly the R136 and R139 discrete actions. -/
abbrev Price := Nat → Int × Int
def point (j : Nat) : Int := 2*(j:Int)+1
def fee (p : Price) (j : Nat) (x : Int) := (1024-x)*(p j).1 + x*(p j).2
def gap (p : Price) (a b r : Nat) (x : Int) :=
  max (fee p r x-fee p a x) (fee p r x-fee p b x)
def risk (p : Price) (a b r : Nat) :=
  max (gap p a b r (point a)) (gap p a b r (point b))

/-- Integer weights m,n cover every rational convex combination
    of the endpoint probabilities, including both endpoints. -/
def mixed (p : Price) (a b r : Nat) (m n : Int) :=
  let num:=m*point a+n*point b
  ((m+n)*1024-num)*(p r).1+num*(p r).2
def regret (p : Price) (a b r : Nat) (m n : Int) :=
  max (mixed p a b r m n-mixed p a b a m n) (mixed p a b r m n-mixed p a b b m n)

theorem affine (p : Price) (a b r : Nat) (m n : Int) :
    mixed p a b r m n=m*fee p r (point a)+n*fee p r (point b) := by
  unfold mixed fee
  grind

theorem envelope (p : Price) (a b r : Nat) (m n : Int) (hm : 0≤m) (hn : 0≤n) :
    regret p a b r m n ≤ (m+n)*risk p a b r := by
  have bound (s : Nat) (h : s=a ∨ s=b) :
      mixed p a b r m n-mixed p a b s m n ≤ (m+n)*risk p a b r := by
    have l : fee p r (point a)-fee p s (point a)≤risk p a b r := by
      unfold risk gap
      rcases h with rfl|rfl <;> omega
    have u : fee p r (point b)-fee p s (point b)≤risk p a b r := by
      unfold risk gap
      rcases h with rfl|rfl <;> omega
    have x:=Int.mul_le_mul_of_nonneg_left l hm
    have y:=Int.mul_le_mul_of_nonneg_left u hn
    rw [affine,affine,Int.add_mul]
    rw [Int.mul_sub] at x y
    omega
  have x:=bound a (Or.inl rfl)
  have y:=bound b (Or.inr rfl)
  unfold regret
  omega

theorem attained (p : Price) (a b r : Nat) :
    risk p a b r=max (regret p a b r 1 0) (regret p a b r 0 1) := by
  simp [risk,gap,regret,affine]

/-- Exhaust all 512 output rows. The original wins ties, then the
    first minimizer in ascending order is retained. -/
def choose (f : Nat → Int) (old j : Nat) := if f j<f old then j else old
def best (p : Price) (a b : Nat) :=
  (List.range 512).foldl (choose (risk p a b)) a

theorem scan (f : Nat→Int) (xs : List Nat) (i : Nat) :
    let j:=xs.foldl (choose f) i
    (j=i ∨ j∈xs) ∧ f j≤f i ∧ ∀ k∈xs, f j≤f k := by
  induction xs generalizing i with
  | nil => simp
  | cons x xs ih =>
    have h:=ih (choose f i x)
    simp only [List.foldl_cons,List.mem_cons]
    simp only [choose] at *
    split <;> grind

theorem optimal (p : Price) (a b : Nat) (ha : a<512) :
    best p a b<512 ∧ ∀ r<512, risk p a b (best p a b)≤risk p a b r := by
  have h:=scan (risk p a b) (List.range 512) a
  simp only [List.mem_range] at h
  unfold best
  exact ⟨h.1.elim (fun e=>by rw [e];exact ha) id,h.2.2⟩

/-- If the true conditional hit count is modeled by midpoint
    numerators in the intervals, its expected aggregate must be
    between the sums. Realized counts can still differ. -/
theorem aggregate (xs : List (Int × Int × Int))
    (h : ∀ s∈xs, s.1≤s.2.1 ∧ s.2.1≤s.2.2) :
    (xs.map Prod.fst).sum ≤ (xs.map fun s=>s.2.1).sum ∧
    (xs.map fun s=>s.2.1).sum ≤ (xs.map fun s=>s.2.2).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have a:=h x (by simp)
    have b:=ih (fun t y=>h t (by simp [y]))
    simp only [List.map_cons,List.sum_cons]
    omega

end TSPred.BorderRegret
