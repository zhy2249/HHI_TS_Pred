module
public import TSPred.DirectionalBracket
@[expose] public section
namespace TSPred.BracketBudget
open DirectionalBracket

/-- A key is one layer and one direction in a 32-position GOP. The
    audited profile admits at most six temporal layers. One original
    R109 expert (second coordinate) gets prior odds 2^k to one. -/
def index (t : Nat) (up : Bool) := 2*t+up.toNat

theorem injective (a b : Nat) (x y : Bool) :
    index a x=index b y ↔ a=b ∧ x=y := by
  cases x <;> cases y <;> simp [index] <;> omega

theorem size (t : Nat) (b : Bool) (h : t<6) : index t b<12 := by
  cases b <;> simp [index] <;> omega

def accepts (k n : Nat) := (2^k+1)^n ≤ 2*(2^k)^n

theorem minimal (k : Nat) (ok : accepts k 12) : 5≤k := by
  by_cases h : k≤4
  · have a : k=0 ∨ k=1 ∨ k=2 ∨ k=3 ∨ k=4 := by omega
    rcases a with a|a|a|a|a <;> subst k <;> simp [accepts] at ok
  · omega

theorem budgeted (n : Nat) (h : n≤12) : accepts 5 n := by
  have all : ∀ i : Fin 13, decide ((2^5+1:Nat)^i.val ≤ 2*((2^5:Nat)^i.val))=true := by decide
  unfold accepts
  exact of_decide_eq_true (all ⟨n,by omega⟩)

def mixture32 (xs : Path) := CausalGate.product xs 1 32
def parent (xs : Path) := (xs.map Prod.snd).prod

theorem lower (gs : List Path) :
    32^gs.length * (gs.map parent).prod ≤ (gs.map mixture32).prod := by
  induction gs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons,List.prod_cons,List.length_cons,Nat.pow_succ]
    have eq : 32^xs.length*32*(parent x*(xs.map parent).prod)=
        32*parent x*(32^xs.length*(xs.map parent).prod) := by ac_rfl
    rw [eq]
    have l : 32*parent x ≤ mixture32 x := by
      unfold parent mixture32
      rw [CausalGate.law]
      omega
    exact Nat.mul_le_mul l ih

/-- In the ideal product the normalized mixture assigns at least half
    the original mass across ALL keys together. The cleared-denominator
    bound is independent of the number of bins. Quantized CABAC must be
    checked separately. -/
theorem oneBit (gs : List Path) (sizeOK : gs.length≤12) :
    33^gs.length*(gs.map parent).prod ≤ 2*(gs.map mixture32).prod := by
  have n : 33^gs.length≤2*32^gs.length := budgeted _ sizeOK
  have t:=Nat.mul_le_mul_right (gs.map parent).prod n
  rw [Nat.mul_assoc] at t
  exact Nat.le_trans t (Nat.mul_le_mul_left 2 (lower gs))

def initial : Int := 5*32768

/-- A single update before saturation leaves the operational prior
    bias intact. Within either segment only previously decoded bins
    enter the state. -/
theorem priorStep (s : Int) (p q : Nat)
    (lo : -(2^63) ≤ initial+s+p-q) (hi : initial+s+p-q<2^63) :
    CausalGate.advance (initial+s) p q = initial+(s+p-q) := by
  rw [CausalGate.normal _ _ _ lo hi]
  omega

end TSPred.BracketBudget
