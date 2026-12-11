module
public import TSPred.TemporalMixture
@[expose] public section
namespace TSPred.TemporalEvidence

def grid : Nat := 2^24
def balance (rows : List (Int×Int)) := (rows.map fun v=>v.1-v.2).sum

theorem balance_append (xs ys : List (Int×Int)) :
    balance (xs++ys)=balance xs+balance ys := by simp [balance]

def potentialCost (F : Int→Rat) (s : Int) : List (Int×Int) → Rat
 | [] => 0
 | (a,b)::xs =>
   let t:=s+a-b
   (a:Rat)-(F t-F s)+potentialCost F t xs

theorem telescopes (F : Int→Rat) (s : Int) (xs : List (Int×Int)) :
    potentialCost F s xs=((xs.map Prod.fst).sum:Int)-(F (s+balance xs)-F s) := by
  induction xs generalizing s with
  | nil => simp [balance,potentialCost];grind
  | cons x xs ih =>
    rcases x with ⟨a,b⟩
    simp only [potentialCost,ih,balance,List.map_cons,List.sum_cons]
    have eq : s+a-b+balance xs=s+(a-b+balance xs) := by omega
    simp only [balance] at eq
    rw [eq];grind

/-- The fractional bit is rounded to the closest 1/128 before looking up
    the certified Q24 mantissa. Only the prediction is rounded. -/
def minority (mantissa : Nat→Nat) (d : Nat) :=
  if d≥25*32768 then 0 else
    let z:=(d+128)/256
    let den:=grid+mantissa (z%128)*2^(z/128)
    (grid*grid+den/2)/den

def weight (mantissa : Nat→Nat) (d : Int) :=
  if d<0 then minority mantissa d.natAbs else grid-minority mantissa d.natAbs

theorem minority_bound (mantissa : Nat→Nat) (d : Nat) : minority mantissa d≤grid := by
  unfold minority
  split
  · omega
  · let den:=grid+mantissa ((d+128)/256%128)*2^((d+128)/256/128)
    change (grid*grid+den/2)/den≤grid
    have le : grid≤den := by unfold den;omega
    have gp : 0<grid := by decide
    have pos : 0<den := by omega
    have prod:=Nat.mul_le_mul_left grid le
    apply Nat.le_of_lt_succ
    rw [Nat.div_lt_iff_lt_mul pos,Nat.succ_mul]
    omega

theorem symmetry (mantissa : Nat→Nat) (s : Int) (h : 0<s) :
    weight mantissa s+weight mantissa (-s)=grid := by
  have a : ¬s<0 := by omega
  have bound:=minority_bound mantissa s.natAbs
  simp [weight,a,h];omega

def rootCertificate (i m : Nat) :=
  (2*m-1)^128≤(2*grid)^128*2^i ∧ (2*grid)^128*2^i<(2*m+1)^128

end TSPred.TemporalEvidence
