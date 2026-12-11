module
public import TSPred.ArithmeticCost
@[expose] public section
namespace TSPred.PictureSelector

/-- Existing slice header has its rbsp alignment one followed by zeros. -/
def alignedBytes (header : Nat) := (header+8)/8
theorem selector_overhead (header : Nat) :
    alignedBytes (header+1)=alignedBytes header+(if header%8=7 then 1 else 0) := by
  unfold alignedBytes;split <;> omega

def marker (header : Nat) (useFast : Bool) (trailing : Nat) :=
   (2*(2*header+(if useFast then 1 else 0))+1)*2^trailing

theorem read_selector (h t : Nat) (b : Bool) :
    (marker h b t/2^t)/2%2=(if b then 1 else 0) ∧ (marker h b t/2^t)/4=h := by
  have nz:=Nat.two_pow_pos t
  cases b <;> simp [marker,Nat.mul_div_cancel _ nz] <;> omega

def fast (a b : Nat) := decide (b≤a)
def price (a b : Nat) (mode : Bool) := if mode then b else a
theorem chosen (a b : Nat) : price a b (fast a b)=min a b := by
  by_cases h:b≤a <;> simp [price,fast,h] <;> omega

def sumOpt (xs : List (Nat×Nat)) := (xs.map fun p=>price p.1 p.2 (fast p.1 p.2)).sum
def sumChoice (xs : List (Nat×Nat)) (choice : Nat×Nat→Bool) :=
  (xs.map fun p=>price p.1 p.2 (choice p)).sum

theorem optimum (xs : List (Nat×Nat)) (select : Nat×Nat→Bool) :
    sumOpt xs≤sumChoice xs select := by
  induction xs with
  | nil=>simp [sumOpt,sumChoice]
  | cons p ps ih=>
    have cell : price p.1 p.2 (fast p.1 p.2)≤price p.1 p.2 (select p) := by
      rw [chosen];unfold price;split <;> omega
    simp only [sumOpt,sumChoice,List.map_cons,List.sum_cons] at ih ⊢
    omega

def pathPrice : List (Nat×Nat)→List Bool→Nat
  | p::ps,b::bs=>price p.1 p.2 b+pathPrice ps bs
  | _,_=>0

theorem any_picture_path (xs : List (Nat×Nat)) (modes : List Bool) (valid : modes.length=xs.length) :
    sumOpt xs≤pathPrice xs modes := by
  induction xs generalizing modes with
  | nil=>cases modes <;> simp_all [sumOpt,pathPrice]
  | cons p ps ih=>
    cases modes with
    | nil=>simp at valid
    | cons b bs=>
      have tail:=ih bs (by simpa using valid)
      have best : price p.1 p.2 (fast p.1 p.2)≤price p.1 p.2 b := by rw [chosen];cases b <;> simp [price] <;> omega
      simpa [sumOpt,pathPrice] using Nat.add_le_add best tail

end TSPred.PictureSelector
