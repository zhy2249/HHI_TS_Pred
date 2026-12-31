import Std

/-!
Finite part of the interface theorem. All statements concern unbounded
natural numbers. C is the size of the protected suffix alphabet, D the
number of incoming labels, A the number of active return words.
-/
namespace EntropyCut

def pack (C D n r : Nat) : Nat × Nat := (C * (n / D) + r, n % D)

def unpack (C D : Nat) (p : Nat × Nat) : Nat × Nat :=
  (p.2 + D * (p.1 / C), p.1 % C)

theorem leftInverse {C D r : Nat} (hc : 0 < C) (hr : r < C) (n : Nat) :
    unpack C D (pack C D n r) = (n, r) := by
  simp only [unpack, pack, Nat.mul_add_div hc, Nat.div_eq_of_lt hr,
             Nat.add_zero, Nat.mul_add_mod, Nat.mod_eq_of_lt hr, Nat.mod_add_div]

theorem rightInverse {C D d : Nat} (hd : 0 < D) (hv : d < D) (z : Nat) :
    pack C D (unpack C D (z,d)).1 (unpack C D (z,d)).2 = (z,d) := by
  simp only [unpack, pack, Nat.add_mul_div_left _ _ hd, Nat.div_eq_of_lt hv,
             Nat.zero_add, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hv]
  rw [Nat.add_comm, Nat.mod_add_div]

theorem capacity {C D : Nat} (hc : 0 < C) (hd : 0 < D) (N M : Nat) :
    (∀ n < N, ∀ r < C, (pack C D n r).1 < M) ↔ N ≤ M / C * D := by
  constructor
  · intro h
    apply Nat.le_of_not_lt
    intro bad
    have hbad := h (M / C * D) bad (M % C) (Nat.mod_lt M hc)
    simp only [pack, Nat.mul_div_cancel _ hd] at hbad
    rw [Nat.add_comm, Nat.mod_add_div] at hbad
    exact Nat.lt_irrefl M hbad
  · intro valid n hn r hr
    have h : n / D < M / C := (Nat.div_lt_iff_lt_mul hd).mpr (Nat.lt_of_lt_of_le hn valid)
    have h1 := Nat.mul_le_mul_left C (Nat.succ_le_of_lt h)
    rw [Nat.mul_succ] at h1
    have h2 := Nat.le_trans h1 (Nat.mul_div_le M C)
    exact Nat.lt_of_lt_of_le (Nat.add_lt_add_left hr _) h2

theorem seam {C D A E M d a r : Nat} (hc : 0 < C) (hd : 0 < D) (ha : 0 < A)
    (cap : E * A ≤ M / C * D) (label : d < E) (active : a < A) (passive : r < C) :
    let p := pack C D (A*d+a) r
    p.1 < M ∧ p.2 < D ∧
    (unpack C D p).1 / A = d ∧ (unpack C D p).1 % A = a ∧ (unpack C D p).2 = r := by
  have h : A*d+a < E*A := by
    have h1 := Nat.mul_le_mul_left A (Nat.succ_le_of_lt label)
    rw [Nat.mul_succ, Nat.mul_comm A E] at h1
    exact Nat.lt_of_lt_of_le (Nat.add_lt_add_left active _) h1
  dsimp only
  refine ⟨(capacity hc hd _ _).mpr cap _ h _ passive, Nat.mod_lt _ hd, ?_⟩
  rw [leftInverse hc passive]
  simp only [Nat.mul_add_div ha, Nat.div_eq_of_lt active, Nat.add_zero, Nat.mul_add_mod,
             Nat.mod_eq_of_lt active, and_self]

#print axioms capacity
#print axioms seam
#print axioms rightInverse
end EntropyCut

namespace EntropyCut
/-- Preserving and reflecting equality at a fixed residue precision. -/
def Compatible (n : Nat) (g : Nat → Nat) : Prop :=
  ∀ x y, g x % n = g y % n ↔ x % n = y % n

theorem residuePair (x y k m : Nat) :
    x % (k*m) = y % (k*m) ↔ x % k = y % k ∧ x / k % m = y / k % m := by
  constructor
  · intro eq
    have lo := congrArg (fun n => n % k) eq
    have hi := congrArg (fun n => n / k) eq
    simp only [Nat.mod_mul_right_mod] at lo
    simp only [Nat.mod_mul_right_div_self] at hi
    exact ⟨lo,hi⟩
  · rintro ⟨a,b⟩
    rw [Nat.mod_mul, Nat.mod_mul, a, b]

/-- A reverse renormalization reattaches the exact k-ary low digit.
    The higher part goes through the previous transcript map. -/
def appendDigit (k : Nat) (g : Nat → Nat) (x : Nat) : Nat :=
  k * g (x / k) + x % k

theorem appendCompatible {k m : Nat} {g : Nat → Nat}
    (hk : 0 < k) (h : Compatible m g) :
    Compatible (k*m) (appendDigit k g) := by
  intro x y
  rw [residuePair, residuePair x y]
  simp only [appendDigit, Nat.mul_add_mod, Nat.mod_eq_of_lt (Nat.mod_lt x hk),
    Nat.mod_eq_of_lt (Nat.mod_lt y hk), Nat.mul_add_div hk,
    Nat.div_eq_of_lt (Nat.mod_lt x hk), Nat.div_eq_of_lt (Nat.mod_lt y hk), Nat.add_zero, h _ _]

theorem composeCompatible {n : Nat} {f g : Nat → Nat}
    (hf : Compatible n f) (hg : Compatible n g) : Compatible n (fun x => f (g x)) := by
  intro x y
  exact (hf _ _).trans (hg _ _)

#print axioms appendCompatible
#print axioms composeCompatible
end EntropyCut
