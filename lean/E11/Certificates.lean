import Std

/- Finite certificates in exact signed ticks. A price ladder is represented
   by its nonnegative jumps. No codec data, floating point or probability
   estimates are assumed. -/
namespace E11
variable {Cut Order : Type}

def span : List (Cut × Nat) → Int
  | [] => 0
  | x :: xs => x.2 + span xs

def excess (p q : Cut → Int) : List (Cut × Nat) → Int
  | [] => 0
  | x :: xs => (x.2 : Int) * (q x.1 - p x.1) + excess p q xs

theorem ladder_upper (p q : Cut → Int) (b : Int)
    (h : ∀ j, q j - p j ≤ b) (w : List (Cut × Nat)) :
    excess p q w ≤ span w * b := by
  induction w with
  | nil => simp [excess, span]
  | cons x xs ih =>
    simp only [excess, span, Int.add_mul]
    apply Int.add_le_add _ ih
    exact Int.mul_le_mul_of_nonneg_left (h x.1) (Int.natCast_nonneg _)

/-- The oracle need only be attainable individually at each cut. There is
    no assumption that the same ordering attains different cuts. -/
theorem minimax_certificate (p upper : Cut → Int) (f : Order → Cut → Int)
    (dominates : ∀ a j, f a j ≤ upper j)
    (realizes : ∀ j, ∃ a, f a j = upper j) (b : Int) :
    (∀ a w, excess p (f a) w ≤ span w * b) ↔ (∀ j, upper j - p j ≤ b) := by
  constructor
  · intro all j
    obtain ⟨a, ha⟩ := realizes j
    simpa [excess, span, ha] using all a [(j, 1)]
  · intro per a w
    apply ladder_upper
    intro j
    have := dominates a j
    have := per j
    omega

theorem one_jump_witness (p upper : Cut → Int) (f : Order → Cut → Int)
    (realizes : ∀ j, ∃ a, f a j = upper j) (j : Cut) :
    ∃ a w, span w = 1 ∧ excess p (f a) w = upper j - p j := by
  obtain ⟨a, ha⟩ := realizes j
  exact ⟨a, [(j, 1)], by simp [span], by simp [excess, ha]⟩

/-- Width of the error interval, ignoring a common additive shift. -/
theorem selection (x y ex ey lo hi : Int)
    (truth : x ≤ y) (forecast : y + ey ≤ x + ex)
    (first : ex ≤ hi) (second : lo ≤ ey) :
    0 ≤ y - x ∧ y - x ≤ hi - lo := by omega

/-- The storage certificate works with any set of competing layouts. -/
theorem budget_gap (d v b cap penalty : Int) (other : Int)
    (cost : other ≤ cap) (nonneg : 0 ≤ penalty)
    (opt : d + penalty * b ≤ v + penalty * other) :
    d - v ≤ penalty * (cap - b) := by
  rw [Int.mul_sub]
  have := Int.mul_le_mul_of_nonneg_left cost nonneg
  omega

/-- A one-step increment of occupied sites at fixed excess and gate. -/
theorem odds_cross (a b k o z : Int) :
    (a + k * o + z) * (b + (o + 1)) < (a + k * (o + 1) + z) * (b + o)
      ↔ a + z < k * b := by
  have h : (a + k * (o + 1) + z) * (b + o) - (a + k * o + z) * (b + (o + 1))
      = k * b - a - z := by grind
  omega

/-- Exact difference in the weighted integer quadratic, for one observation. -/
theorem price_update (w e u : Int) :
    w * ((e - u) * (e - u) - e * e) = w * u * u - 2 * (w * e) * u := by grind

def difference (h g u : Int) := h * u * u - 2 * g * u

theorem nonnegative_step (h g u : Int) (hp : 0 ≤ h)
    (g1 : 2 * g ≤ h) (gu : 0 ≤ u) : 0 ≤ difference h g u := by
  unfold difference
  by_cases a : u = 0
  · simp [a]
  · have hh : h ≤ h * u := by
      have h1 : 1 ≤ u := by omega
      simpa using Int.mul_le_mul_of_nonneg_left h1 hp
    have h2 : 0 ≤ h * u - 2 * g := by omega
    simpa [Int.sub_mul] using Int.mul_nonneg h2 gu

theorem no_descent_iff (h g : Int) (hp : 0 ≤ h) :
    (∀ u : Int, 0 ≤ difference h g u) ↔ (-h ≤ 2 * g ∧ 2 * g ≤ h) := by
  constructor
  · intro h0
    have a := h0 1
    have b := h0 (-1)
    simp [difference] at a b
    omega
  · rintro ⟨lo, hi⟩ u
    by_cases h0 : 0 ≤ u
    · exact nonnegative_step h g u hp hi h0
    · have eq : difference h (-g) (-u) = difference h g u := by
        unfold difference
        grind
      rw [← eq]
      apply nonnegative_step h (-g) (-u) hp <;> omega

end E11
#print axioms E11.minimax_certificate
#print axioms E11.odds_cross
#print axioms E11.no_descent_iff

