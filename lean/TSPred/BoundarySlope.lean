module
public import Std
@[expose] public section
namespace TSPred.BoundarySlope

def correlation (xs : List (Int×Int)) := (xs.map fun p=>p.1*p.2).sum
def energy (xs : List (Int×Int)) := (xs.map fun p=>p.2*p.2).sum
def square (a : Int) := a*a
def residual (xs : List (Int×Int)) (k : Int) := (xs.map fun p=>square (8*p.1-k*p.2)).sum
def cost (v n k : Int) := k*(k*v-16*n)
theorem objective (xs : List (Int×Int)) (k : Int) : residual xs k =
    residual xs 0 + cost (energy xs) (correlation xs) k := by
  induction xs with
  | nil => simp [residual,energy,correlation,cost]
  | cons p xs ih =>
    simp only [residual,energy,correlation,List.map_cons,List.sum_cons,square,Int.zero_mul,Int.sub_zero,cost] at ih ⊢
    grind

def pick (v n : Int) (a b : Nat) := if cost v n b < cost v n a then b else a
def best (v n : Int) := (List.range 9).foldl (pick v n) 0

theorem selected (v n : Int) (a b : Nat) :
    cost v n (pick v n a b)≤cost v n a ∧ cost v n (pick v n a b)≤cost v n b := by
  unfold pick;split <;> omega

theorem folded (v n : Int) (xs : List Nat) (a : Nat) :
    cost v n (show Nat from xs.foldl (pick v n) a) ≤ cost v n a ∧
    ∀ b∈xs, cost v n (show Nat from xs.foldl (pick v n) a) ≤ cost v n b := by
  induction xs generalizing a with
  | nil=>simp
  | cons h t ih =>
    have p:=selected v n a h
    have q:=ih (pick v n a h)
    simp only [List.foldl_cons,List.mem_cons]
    exact ⟨Int.le_trans q.1 p.1, fun b m=>by rcases m with rfl|m;exact Int.le_trans q.1 p.2;exact q.2 _ m⟩

theorem minimizes (xs : List (Int×Int)) {k : Nat} (valid : k≤8) :
    residual xs (best (energy xs) (correlation xs)) ≤ residual xs k := by
  rw [objective xs _,objective xs (k:Int)]
  exact Int.add_le_add_left ((folded (energy xs) (correlation xs) (List.range 9) 0).2 k (by simp;omega)) _

def rounded (d z : Int) := if z<0 then -((-z+d/2)/d) else (z+d/2)/d
def target (r g pred : Int) (k : Nat) := r + rounded 8 (k*g) - pred
def pairTarget (a b : Int) := rounded 2 (a+b)

theorem original (r g p : Int) : target r g p 8 = r+g-p := by
  unfold target rounded;split <;> omega

/-- The entropy symbol is the difference to the sign minimizer conditional on
    earlier *true* signs. Encoder and decoder can use any common predictor. -/
def pack (forecast : List Bool → Bool) (past : List Bool) : List Bool → List Bool
  | []=>[]
  | bit::rest => xor bit (forecast past) :: pack forecast (bit::past) rest
def unpack (forecast : List Bool → Bool) (past : List Bool) : List Bool → List Bool
  | []=>[]
  | bit::rest =>
    let sign:=xor bit (forecast past)
    sign :: unpack forecast (sign::past) rest

theorem sync (forecast : List Bool → Bool) (past xs : List Bool) :
    unpack forecast past (pack forecast past xs)=xs := by
  induction xs generalizing past with
  | nil=>rfl
  | cons b xs ih =>
    simp only [pack,unpack]
    have h : xor (xor b (forecast past)) (forecast past)=b := by cases b <;> cases forecast past <;> rfl
    rw [h,ih]

end TSPred.BoundarySlope
