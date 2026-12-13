module
public import TSPred.BracketOdds
@[expose] public section
namespace TSPred.OriginContrast

/-- The test uses only regular significant-coefficient decisions. The
    caller has already excluded inferred bins and transform-skip coding.
    p is the raster index after the codec's actual scan permutation. -/
def bucket (nst width p : Nat) :=
  if nst ≠ 0 then 0 else if p=0 then 1 else if p=1 ∨ p=width then 2 else 0

theorem membership (w x y : Nat) (hw : 1<w) (hx : x<w) :
    (bucket 0 w (x+y*w) = 1 ↔ x+y=0) ∧
    (bucket 0 w (x+y*w) = 2 ↔ x+y=1) := by
  by_cases hy : 2≤y
  · have h:=Nat.mul_le_mul_right w hy
    have h₁ : x+y*w ≠ 0 := by omega
    have h₂ : x+y*w ≠ 1 := by omega
    have h₃ : x+y*w ≠ w := by omega
    unfold bucket
    grind
  · have h : y=0 ∨ y=1 := by omega
    rcases h with h|h <;> subst y <;> unfold bucket <;> grind

/-- The unnormalised response of a linear transform row to an additive
    block offset is its row sum times that offset. This statement is
    about the prediction hypothesis, not the encoder's RDOQ output. -/
def dot (xs : List (Int×Int)) (shift : Int) :=
  (xs.map fun a => a.1*(a.2+shift)).sum

theorem translation (xs : List (Int×Int)) (shift : Int) :
    dot xs shift = dot xs 0 + shift*(xs.map Prod.fst).sum := by
  induction xs with
  | nil => simp [dot]
  | cons a xs ih =>
    simp only [dot,List.map_cons,List.sum_cons] at *
    grind

theorem reject_constant (xs : List (Int×Int)) (shift : Int)
    (h : (xs.map Prod.fst).sum=0) : dot xs shift=dot xs 0 := by
  rw [translation,h]
  simp

/-- Compare the mass of the integer quantization dead zone before and
    after a one-step positive offset. An even profile decreasing in
    absolute distance makes the right side nonpositive. -/
def quiet (mass : Nat → Int) (radius shift : Nat) :=
  ((List.range (2*radius+1)).map (fun i : Nat =>
    mass (Int.natAbs ((i:Int) - radius + shift)))).sum

theorem movement (mass : Nat → Int) (r k : Nat) :
    quiet mass r (k+1)-quiet mass r k =
    mass (r+k+1)-mass (Int.natAbs ((k:Int)-r)) := by
  let v := fun i : Nat => mass (Int.natAbs ((i:Int) - r + k))
  have shift : quiet mass r (k+1) =
      ((List.range (2*r+1)).map (fun i => v (i+1))).sum := by
    unfold quiet v
    congr 2
    funext i
    rw [show (i:Int)-r+((k+1:Nat):Int)=((i+1:Nat):Int)-r+k by omega]
  have telescope (n : Nat) :
      ((List.range n).map (fun i => v (i+1))).sum - ((List.range n).map v).sum =
      v n - v 0 := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [List.range_succ]
      simp only [List.map_append,List.map_cons,List.map_nil,List.sum_append,List.sum_cons,List.sum_nil]
      omega
  rw [shift]
  unfold quiet
  rw [telescope]
  unfold v
  rw [show Int.natAbs (((2*r+1:Nat):Int)-r+k)=r+k+1 by omega,
      show ((0:Nat):Int)-r+k=(k:Int)-r by omega]

theorem nonincreasing (mass : Nat → Int) (r k : Nat)
    (decays : ∀ x y : Nat, x≤y → mass y≤mass x) :
    quiet mass r (k+1) ≤ quiet mass r k := by
  have h:=movement mass r k
  have order:=decays (Int.natAbs ((k:Int)-r)) (r+k+1) (by omega)
  omega

end TSPred.OriginContrast
