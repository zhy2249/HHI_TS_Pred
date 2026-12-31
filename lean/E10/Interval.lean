import Std

/- E10. Integer state, exact routing and local cost identities. No Mathlib. -/
namespace ATGE10

def sat (x lo hi : Int) : Int := min hi (max lo x)

structure Rule where
  d : Int
  lo : Int
  hi : Int
  valid : lo ≤ hi

def act (a : Rule) (s : Int) := sat (s + a.d) a.lo a.hi

theorem monotone (a : Rule) (x y : Int) (h : x ≤ y) : act a x ≤ act a y := by
  unfold act sat
  omega

def join (a b : Rule) : Rule :=
  ⟨a.d+b.d, act b a.lo, act b a.hi, monotone b _ _ a.valid⟩

theorem compose (a b : Rule) (s : Int) :
    act (join a b) s = act b (act a s) := by
  have ha := a.valid
  have hb := b.valid
  simp only [act, join, sat]
  omega

theorem assoc (a b c : Rule) : join (join a b) c = join a (join b c) := by
  have e := compose b c a.lo
  have f := compose b c a.hi
  simp only [join] at e f
  simp only [join, e, f, Int.add_assoc]

theorem gap (a : Rule) (s : Int) :
    act a (s+1) ≠ act a s ↔ a.lo ≤ s+a.d ∧ s+a.d < a.hi := by
  have h := a.valid
  unfold act sat
  omega

theorem head_irrelevant (a : Rule) (x y z : Int) (xy : x ≤ y) (yz : y ≤ z)
    (f : Int → Int) (hf : ∀ i j, i ≤ j → f i ≤ f j)
    (eq : f (act a x) = f (act a z)) :
    f (act a y) = f (act a x) := by
  have u := hf _ _ (monotone a x y xy)
  have v := hf _ _ (monotone a y z yz)
  omega

theorem no_gap (f : Int → Int) (x : Int) (n : Nat)
    (h : ∀ y, x ≤ y → y < x+(n:Int) → f (y+1) = f y) :
    f (x+(n:Int)) = f x := by
  induction n with
  | zero => simp
  | succ n ih =>
    have h1 := ih (by intro y a b; exact h y a (by omega))
    have h2 := h (x+(n:Int)) (by omega) (by omega)
    rw [show x+(↑(n+1):Int) = x+(n:Int)+1 by omega, h2, h1]

theorem criterion (f : Int → Int) (hf : ∀ i j, i ≤ j → f i ≤ f j)
    (x z : Int) (xz : x ≤ z) :
    f z = f x ↔ ∀ y, x ≤ y → y < z → f (y+1) = f y := by
  constructor
  · intro e y yl yh
    have h1 := hf x y yl
    have h2 := hf y (y+1) (by omega)
    have h3 := hf (y+1) z (by omega)
    omega
  · intro h
    have u : x + ((z-x).toNat : Int) = z := by omega
    have v := no_gap f x (z-x).toNat (by rw [u]; exact h)
    rwa [u] at v

def low (c : Int → Int) (x l : Int) := if x < l then c l - c x else 0
def high (c : Int → Int) (x u : Int) := if u < x then c u - c x else 0

theorem decompose (c : Int → Int) (x l u : Int) (h : l ≤ u) :
    c (sat x l u) = c x + low c x l + high c x u := by
  by_cases h1 : x < l
  · have e : sat x l u = l := by unfold sat; omega
    rw [e, low, ite_eq_left h1, high, ite_eq_right (show ¬ u < x by omega)]
    omega
  · by_cases h2 : u < x
    · have e : sat x l u = u := by unfold sat; omega
      rw [e, low, ite_eq_right h1, high, ite_eq_left h2]
      omega
    · have e : sat x l u = x := by unfold sat; omega
      rw [e, low, ite_eq_right h1, high, ite_eq_right h2]
      omega

theorem sum_decompose (c : Int → Int → Int) (xs : List Int) (l u : Int) (h : l ≤ u) :
    (xs.map (fun s => c s (sat s l u))).sum =
      (xs.map (fun s => c s s)).sum +
      (xs.map (fun s => low (c s) s l)).sum +
      (xs.map (fun s => high (c s) s u)).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons, ih, decompose (c x) x l u h]
    omega

theorem prefix_minimum (A B : Int → Int) (N : Int) (p : Int → Int) (m : Int)
    (valid : ∀ j, 0 ≤ j → j ≤ N → 0 ≤ p j ∧ p j ≤ j)
    (prefixOk : ∀ i j, 0 ≤ i → i ≤ j → j ≤ N → A (p j) ≤ A i)
    (bound : 0 ≤ m ∧ m ≤ N)
    (best : ∀ j, 0 ≤ j → j ≤ N → A (p m)+B m ≤ A (p j)+B j) :
    0 ≤ p m ∧ p m ≤ m ∧ ∀ i j, 0 ≤ i → i ≤ j → j ≤ N → A (p m)+B m ≤ A i+B j := by
  obtain ⟨a,b⟩ := valid m bound.1 bound.2
  refine ⟨a,b,?_⟩
  intro i j t r q
  have u := prefixOk i j t r q
  have v := best j (by omega) q
  omega

#print axioms compose
#print axioms assoc
#print axioms gap
#print axioms head_irrelevant
#print axioms criterion
#print axioms sum_decompose
#print axioms prefix_minimum
end ATGE10
