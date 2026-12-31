import Std

/-!
E3. Natural numbers denote exact ranks. The first path has M terminal
states and no surplus bits; the second has N states and G=2^gap possible
passive suffixes. r is the preimage of the desired suffix under the second
path's residue permutation. The code is independent of the actual suffix.
-/
namespace E3

inductive Route where
  | first (rank : Nat)
  | second (rank : Nat)
deriving Repr, DecidableEq

def select (M G q r : Nat) : Route :=
  if q < M then .first q else .second (G * (q-M) + r)

def rank (M G : Nat) : Route → Nat
  | .first z => z
  | .second z => M + z / G

def legal (M N : Nat) : Route → Prop
  | .first z => z < M
  | .second z => z < N

def agrees (G r : Nat) : Route → Prop
  | .first _ => True
  | .second z => z % G = r

theorem restore {G r : Nat} (hg : 0 < G) (hr : r < G) (M q : Nat) :
    rank M G (select M G q r) = q ∧ agrees G r (select M G q r) := by
  unfold select
  split
  · simp [rank, agrees]
  · simp only [rank, agrees, Nat.mul_add_div hg, Nat.div_eq_of_lt hr, Nat.mul_add_mod,
      Nat.mod_eq_of_lt hr]
    exact ⟨by omega, trivial⟩

/-- Exact common-depth capacity of the explicit construction. -/
theorem capacity {G : Nat} (hg : 0 < G) (M N J : Nat) :
    (∀ q < J, ∀ r < G, legal M N (select M G q r)) ↔ J ≤ M + N / G := by
  constructor
  · intro valid
    apply Nat.le_of_not_lt
    intro bad
    have h := valid (M+N/G) bad (N%G) (Nat.mod_lt N hg)
    simp only [select, ite_eq_right (Nat.not_lt_of_ge (Nat.le_add_right M (N/G))), legal,
      Nat.add_sub_cancel_left, Nat.div_add_mod] at h
    exact Nat.lt_irrefl _ h
  · intro hj q hq r hr
    unfold select
    split
    · assumption
    · have a : q - M + 1 ≤ N / G := by omega
      have b := Nat.mul_le_mul_left G a
      rw [Nat.mul_succ] at b
      exact Nat.lt_of_lt_of_le (Nat.add_lt_add_left hr _) (Nat.le_trans b (Nat.mul_div_le _ _))

/-- Joint payload index (next label times radix A plus active return word)
and suffix constraint are simultaneously recovered. -/
theorem transfer {M N G D A F e u r : Nat}
    (hg : 0 < G) (hd : 0 < D) (ha : 0 < A)
    (fits : F*A ≤ (M+N/G)*D) (he : e < F) (hu : u < A) (hr : r < G) :
    let n := A*e + u
    let path := select M G (n / D) r
    let recovered := (n % D) + D * rank M G path
    legal M N path ∧ agrees G r path ∧ n % D < D ∧
      recovered / A = e ∧ recovered % A = u := by
  have h : A*e+u < F*A := by
    have m := Nat.mul_le_mul_left A (Nat.succ_le_of_lt he)
    rw [Nat.mul_succ, Nat.mul_comm A F] at m
    exact Nat.lt_of_lt_of_le (Nat.add_lt_add_left hu _) m
  have q := (Nat.div_lt_iff_lt_mul hd).mpr (Nat.lt_of_lt_of_le h fits)
  dsimp only
  refine ⟨(capacity hg M N _).mpr (Nat.le_refl _) _ q _ hr, (restore hg hr M _).2,
          Nat.mod_lt _ hd, ?_⟩
  rw [(restore hg hr M _).1, Nat.mod_add_div]
  simp only [Nat.mul_add_div ha, Nat.div_eq_of_lt hu, Nat.add_zero, Nat.mul_add_mod,
             Nat.mod_eq_of_lt hu, and_self]

/-- Discarding a fractional tail never discards an entire shortest-path state. -/
theorem loss {G : Nat} (hg : 0 < G) (M N : Nat) :
    (M+N/G)*G ≤ M*G+N ∧ M*G+N < (M+N/G+1)*G := by
  have h := Nat.mod_lt N hg
  have e := Nat.div_add_mod N G
  rw [Nat.mul_comm G] at e
  rw [Nat.add_mul, Nat.add_mul, Nat.one_mul, Nat.add_mul]
  omega

/-- Changing a representative cannot affect any suffix, as long as the
observable and the update factor through the same public object. -/
theorem continuation {State Action Object : Type} (observe : State → Action → Object)
    (step : State → Object → State) (s : State) (x y : Action)
    (same : observe s x = observe s y) (tail : List Action) :
    tail.foldl (fun u a => step u (observe u a)) (step s (observe s x)) =
    tail.foldl (fun u a => step u (observe u a)) (step s (observe s y)) := by
  rw [same]

#print axioms transfer
#print axioms loss
#print axioms continuation
end E3
