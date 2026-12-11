module
public import TSPred.TerminalSign
@[expose] public section
namespace TSPred.PairedParityRepair
open TSPred.DependentSupport

/-- Low bit first in this local word, i.e., the first transition visited by
    the native reverse scan. Flipping the two endpoints is an involution. -/
def walk (packed : Nat) : Nat → Nat → Nat → Nat
  | 0,s,_=>s
  | n+1,s,w=>walk packed n (transition packed s (w%2)) (w/2)

theorem neutral4 (s : Fin 4) (w : Fin 8) :
    walk (table 1) 3 s w = walk (table 1) 3 s (w.val ^^^ 5) := by decide +revert

theorem neutral8 (s : Fin 8) (w : Fin 32) :
    walk (table 2) 5 s w = walk (table 2) 5 s (w.val ^^^ 17) := by decide +revert

def weight (d i : Nat) := (i/d)%2

theorem opposite (d i : Nat) (pos:0<d) : weight d i + weight d (i+d)=1 := by
  unfold weight;rw [Nat.add_div_right i pos];omega

theorem neighbour_parity (a b : Int) (close : (a-b).natAbs=1) : a.natAbs%2+b.natAbs%2=1 := by
  omega

theorem toggles (u v a b : Nat) (pair : u+v=1) (parity : a%2+b%2=1) :
    (u*a+v*b)%2 + (u*b+v*a)%2=1 := by
  have h:u=0 ∨ u=1:=by omega
  rcases h with h|h <;> subst u <;> simp_all <;> omega

theorem unchanged_sums (a b : Int) :
    a.natAbs + b.natAbs = b.natAbs + a.natAbs ∧
    (if a=0 then 0 else 1)+(if b=0 then 0 else 1)=(if b=0 then 0 else 1)+(if a=0 then 0 else 1) := by
  constructor <;> omega

/-- Identical endpoint states imply identical phase-dependent nominal
    reconstruction indices throughout the untouched suffix. -/
def dequantTrace (packed : Nat) (s : Nat) : List Nat → List Nat
  | []=>[]
  | a::tail=>(if a=0 then 0 else 2*a-s%2)::dequantTrace packed (transition packed s (a%2)) tail

theorem after4 (s : Fin 4) (w : Fin 8) (tail : List Nat) :
    dequantTrace (table 1) (walk (table 1) 3 s w) tail =
    dequantTrace (table 1) (walk (table 1) 3 s (w.val ^^^ 5)) tail := by rw [neutral4]

theorem after8 (s : Fin 8) (w : Fin 32) (tail : List Nat) :
    dequantTrace (table 2) (walk (table 2) 5 s w) tail =
    dequantTrace (table 2) (walk (table 2) 5 s (w.val ^^^ 17)) tail := by rw [neutral8]

end TSPred.PairedParityRepair
