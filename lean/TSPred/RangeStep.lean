module
public import TSPred.ArithmeticCost
public import TSPred.BracketOdds
@[expose] public section
namespace TSPred.RangeStep

/-- A candidate single-unit edit to the R131 arithmetic interval.
    The native MPS identity is kept. Odd ranges allow ceiling(r/2).
    All scores are 1024 times the Q15 one-symbol expected log cost. -/
def folded (j : Nat) := min j (511-j)
def nominal (r m : Nat) := 1+r*m/512
def cap (r : Nat) := (r+1)/2
def legal (r w : Nat) := 1≤w ∧ w≤cap r

def value (L : Nat→Int) (r m w : Nat) : Int :=
  let p := 2*(m:Int)+1
  p*L w + (1024-p)*L (r-w)
def cost (L : Nat→Int) (r m w : Nat) := 1024*L r-value L r m w

def gain (L : Nat→Int) (r m : Nat) :=
  let w:=nominal r m
  let left:=value L r m (max 1 (w-1))
  let right:=value L r m (min (cap r) (w+1))
  max 0 (max left right-value L r m w)

theorem same (j r : Nat) : nominal r (folded j)=BracketOdds.lps j r := by
  exact Nat.add_comm 1 _

theorem nativeLegal (r m : Nat) (range : 64≤r ∧ r≤510) (h : m≤255) :
    legal r (nominal r m) := by
  have := Nat.mul_le_mul_left r h
  unfold legal nominal cap
  omega

theorem neighbours (r w : Nat) (range : 64≤r ∧ r≤510) (h : legal r w) :
    legal r (max 1 (w-1)) ∧ legal r (min (cap r) (w+1)) := by
  unfold legal cap at *
  omega

theorem partition (r w : Nat) (range : 64≤r ∧ r≤510) (h : legal r w) :
    64≤w*2^(ArithmeticCost.renormLps w) ∧ w*2^(ArithmeticCost.renormLps w)≤510 ∧
    64≤(if r-w<256 then 2*(r-w) else r-w) ∧ (if r-w<256 then 2*(r-w) else r-w)≤510 := by
  unfold legal cap at h
  have := ArithmeticCost.lps_range (w:=w) (by omega)
  split <;> omega

theorem single (L : Nat→Int) (r m w : Nat) (valid : legal r w)
    (near : w≤nominal r m+1 ∧ nominal r m≤w+1) :
    cost L r m (nominal r m)-cost L r m w ≤ gain L r m := by
  have choices : w=nominal r m ∨ w=max 1 (nominal r m-1) ∨ w=min (cap r) (nominal r m+1) := by
    unfold legal at valid
    omega
  dsimp only [cost,gain]
  rcases choices with e|e|e <;> rw [e] <;> omega

structure Event where
  r : Nat
  m : Nat
  w : Nat

def conforms (e : Event) :=
  (64≤e.r ∧ e.r≤510) ∧ e.m≤255 ∧ legal e.r e.w ∧
  (e.w≤nominal e.r e.m+1 ∧ nominal e.r e.m≤e.w+1)
def savings (L : Nat→Int) (e : Event) := cost L e.r e.m (nominal e.r e.m)-cost L e.r e.m e.w
def small (e : Event) : Int := if e.r<256 then 1 else 0

/-- The checker constructs both maxima by enumeration and certifies
    the pointwise premise for every feasible range/row combination.
    A whole-profile bound may charge *all* observed small ranges even if
    only a subset of these events changed their row. -/
theorem envelope (L U : Nat→Int) (v : Int) (xs : List Event)
    (cert : ∀ r m, 64≤r → r≤510 → m≤255 →
      gain L r m ≤ U m + (if r<256 then v else 0))
    (ok : ∀ e∈xs, conforms e) :
    (xs.map (savings L)).sum ≤ (xs.map fun e=>U e.m).sum + (xs.map small).sum*v := by
  induction xs with
  | nil => simp
  | cons e t ih =>
    obtain ⟨⟨a,b⟩,c,d,f⟩:=ok e (by simp)
    have step:=Int.le_trans (single L _ _ _ d f) (cert _ _ a b c)
    have rest:=ih (fun x h=>ok x (by simp [h]))
    simp only [List.map_cons,List.sum_cons,Int.add_mul]
    unfold savings at *
    unfold small at *
    split <;> simp_all only [ite_true,ite_false,Int.one_mul,Int.zero_mul] <;> omega

end TSPred.RangeStep
