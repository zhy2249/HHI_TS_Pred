module
public import TSPred.NativePartition
@[expose] public section
namespace TSPred.ConditionalOdds

/-- The two effective native windows, before updating a context. -/
def trend (fast slow : Nat) := if fast < slow then 0 else if fast = slow then 1 else 2

/-- Apply rational odds tilt to the native midpoint and choose its nearest row.
    Exact boundaries go upward. The finite search admits [-64,64]. -/
def row (j : Nat) (d : Int) : Nat :=
  let one := (64+d.toNat)*(2*j+1)
  let other :=  (64+(-d).toNat)*(1023-2*j)
  min 511 (512*one/(one+other))

def adjust (p : Nat) (d : Int) := 64*row (p/64) d + p%64

theorem legal (p : Nat) (d : Int) : adjust p d < 32768 := by
  have h : row (p/64) d ≤ 511 := Nat.min_le_left _ _
  unfold adjust; omega

theorem selected_index (p : Nat) (d : Int) : adjust p d / 64 = row (p/64) d := by
  unfold adjust; omega

theorem keep (j : Nat) (h : j<512) : row j 0 = j := by
  have hz : 64*(2*j+1)+64*(1023-2*j)=65536 := by omega
  simp only [row, Int.toNat_zero, Int.neg_zero, Nat.add_zero, hz]
  omega

theorem identity (p : Nat) (h : p<32768) : adjust p 0 = p := by
  simp only [adjust,keep _ (by omega : p/64<512)]
  omega

def signedWord (d : Int) := if d > 0 then 2*d.natAbs-1 else 2*d.natAbs
def leafBits (d : Int) := 2 + 2*(signedWord d + 1).log2

inductive Tree where
  | leaf (d : Int)
  | fork (lo hi : Tree)
deriving Repr

def Tree.price (price : Nat → Nat → Int → Nat) (slot width : Nat) : Tree → Nat
  | .leaf d => price slot width d + leafBits d * 32768
  | .fork l r => 32768 + l.price price slot (width/2) + r.price price (slot+width/2) (width/2)

inductive Admissible (ds : List Int) : Nat → Tree → Prop where
  | leaf (n d) (allowed : d ∈ ds) : Admissible ds n (.leaf d)
  | fork {n l r} : Admissible ds n l → Admissible ds n r → Admissible ds (n+1) (.fork l r)

def low (a : Nat) (xs : List Nat) := xs.foldl min a

theorem low_le (a : Nat) (xs : List Nat) : low a xs ≤ a ∧ ∀ x ∈ xs, low a xs ≤ x := by
  induction xs generalizing a with
  | nil => simp [low]
  | cons b xs ih =>
    have t := ih (min a b)
    change low (min a b) xs ≤ a ∧ ∀ x ∈ b :: xs, low (min a b) xs ≤ x
    exact ⟨by omega,fun x h => by rcases List.mem_cons.mp h with e|e; subst x;omega;exact t.2 _ e⟩

/-- Width=2^depth. Zero tilt is always available. -/
def cost (price : Nat → Nat → Int → Nat) (extra : List Int) (slot : Nat) : Nat → Nat
  | 0 => low ((Tree.leaf 0).price price slot 1) (extra.map fun d => (Tree.leaf d).price price slot 1)
  | n+1 =>
    let leaves := low ((Tree.leaf 0).price price slot (2^(n+1)))
                      (extra.map fun d => (Tree.leaf d).price price slot (2^(n+1)))
    min leaves (32768 + cost price extra slot n + cost price extra (slot+2^n) n)
termination_by depth => depth

/-- Pointwise bound for the actual supplied additive integer objective. -/
theorem dominates (price : Nat → Nat → Int → Nat) (ds : List Int) (slot : Nat)
    {n t} (ok : Admissible (0::ds) n t) : cost price ds slot n ≤ t.price price slot (2^n) := by
  induction ok generalizing slot with
  | leaf n d h =>
    let f := fun e : Int => (Tree.leaf e).price price slot (2^n)
    have L := low_le (f 0) (ds.map f)
    have v : low (f 0) (ds.map f) ≤ f d := by
      rcases List.mem_cons.mp h with e|m
      · subst d; exact L.1
      · exact L.2 _ (List.mem_map.mpr ⟨d,m,rfl⟩)
    cases n with
    | zero => simpa [cost,f] using v
    | succ n => rw [cost];exact Nat.le_trans (Nat.min_le_left _ _) v
  | @fork n l r _ _ hl hr =>
    have eq : 2^(n+1)/2=2^n := by simp [Nat.pow_succ]
    rw [cost]
    simp only [Tree.price,eq]
    exact Nat.le_trans (Nat.min_le_right _ _) (by have a:=hl slot; have b:=hr (slot+2^n); omega)

theorem low_in (a : Nat) (xs : List Nat) : low a xs ∈ a :: xs := by
  induction xs generalizing a with
  | nil => simp [low]
  | cons b xs ih =>
    change low (min a b) xs ∈ a :: b :: xs
    rcases List.mem_cons.mp (ih (min a b)) with eq|mem
    · rw [eq]
      by_cases order : a ≤ b
      · simp [Nat.min_eq_left order]
      · simp [Nat.min_eq_right (by omega : b ≤ a)]
    · simp [mem]

theorem leaf_attained (p : Nat → Nat → Int → Nat) (ds : List Int) (s width : Nat) :
    ∃ d ∈ 0 :: ds, (Tree.leaf d).price p s width =
      low ((Tree.leaf 0).price p s width) (ds.map fun e => (Tree.leaf e).price p s width) := by
  let f := fun d : Int => (Tree.leaf d).price p s width
  have hit := low_in (f 0) (ds.map f)
  rcases List.mem_cons.mp hit with h|h
  · exact ⟨0,by simp,h.symm⟩
  · obtain ⟨d,mem,eq⟩ := List.mem_map.mp h
    exact ⟨d,List.mem_cons_of_mem _ mem,eq⟩

theorem attained (p : Nat → Nat → Int → Nat) (ds : List Int) (s n : Nat) :
    ∃ t, Admissible (0::ds) n t ∧ t.price p s (2^n) = cost p ds s n := by
  induction n generalizing s with
  | zero =>
    obtain ⟨d,m,h⟩ := leaf_attained p ds s 1
    exact ⟨.leaf d,.leaf 0 d m,by simpa [cost] using h⟩
  | succ n ih =>
    obtain ⟨d,m,h⟩ := leaf_attained p ds s (2^(n+1))
    let a := (Tree.leaf d).price p s (2^(n+1))
    let b := 32768+cost p ds s n+cost p ds (s+2^n) n
    by_cases order : a ≤ b
    · refine ⟨.leaf d,.leaf _ d m,?_⟩
      rw [cost,←h];exact (Nat.min_eq_left order).symm
    · obtain ⟨l,lo,lh⟩ := ih s
      obtain ⟨r,ro,rh⟩ := ih (s+2^n)
      refine ⟨.fork l r,.fork lo ro,?_⟩
      rw [cost,←h,Nat.min_eq_right (by omega : b≤a)]
      have e : 2^(n+1)/2=2^n := by simp [Nat.pow_succ]
      simp only [Tree.price,e,lh,rh,b]

end TSPred.ConditionalOdds
