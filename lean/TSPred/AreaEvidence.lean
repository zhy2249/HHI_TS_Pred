module
public import TSPred.TemporalHorizon
public import TSPred.SignMargin
@[expose] public section
namespace TSPred.AreaEvidence

/-- Before learning whether the present block was selected as a leaf, the
    likelihood of k hits and n-k misses in independent observations is
    proportional to this product. Permutation counts cancel in its ratio. -/
def bernoulli (present absent k miss : Nat) := present^k*absent^miss

theorem replicate (p z k m a b : Nat) :
    bernoulli p z (k+a) (m+b) = bernoulli p z k m * bernoulli p z a b := by
  simp [bernoulli,Nat.pow_add,Nat.mul_assoc,Nat.mul_left_comm]

/-- Same observed fraction need not give the same evidence. -/
theorem double (p z k m : Nat) : bernoulli p z (k+k) (m+m) = (bernoulli p z k m)^2 := by
  rw [replicate];simp [Nat.pow_succ]

/-- Selecting a coding leaf may change support odds even at the same area;
    this exact cross-multiplied statement needs no independence of selection. -/
theorem leaf_odds (prior₁ prior₀ keep₁ keep₀ : Rat) :
    (prior₁*keep₁)*prior₀-prior₁*(prior₀*keep₀)=prior₁*prior₀*(keep₁-keep₀) := by grind

def bucket (n : Nat) := min 10 n.log2

theorem size_bound (n : Nat) : bucket n≤10 := Nat.min_le_left _ _

inductive Tree where
  | leaf
  | fork (left right : Tree)
deriving Repr

/-- A leaf chooses its actual native fee (including the model code). Splits
    are allowed only at the fixed dyadic midpoint of the logarithmic bands. -/
def best (cost : Nat→Nat→Nat) (lo depth : Nat) : Nat :=
  match depth with
  | 0 => cost lo 0
  | k+1 => min (cost lo (k+1)) (32768+best cost lo k+best cost (lo+2^k) k)

def price (cost : Nat→Nat→Nat) (lo depth : Nat) : Tree→Nat
 | .leaf => cost lo depth
 | .fork a b => match depth with
   | 0 => cost lo 0
   | k+1 => 32768+price cost lo k a+price cost (lo+2^k) k b

theorem tree_optimal (fee : Nat→Nat→Nat) (t : Tree) (lo d : Nat) :
    best fee lo d≤price fee lo d t := by
  induction d generalizing lo t with
  | zero => cases t <;> simp [best,price]
  | succ d ih =>
    cases t with
    | leaf => exact Nat.min_le_left _ _
    | fork a b =>
      exact Nat.le_trans (Nat.min_le_right _ _) (Nat.add_le_add (Nat.add_le_add_left (ih a lo) _) (ih b (lo+2^d)))

end TSPred.AreaEvidence
