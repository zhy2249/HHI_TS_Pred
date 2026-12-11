module
public import TSPred.LastMagnitude
public import TSPred.SupportExtent
public import TSPred.TemporalZero
@[expose] public section
namespace TSPred.TemporalMixture
open LastMagnitude

/-- Separate causal expert pairs for each spatial band. The ideal mixture
    gives one half of the two likelihoods' sum in each non-empty class. -/
def bestProduct (xs : List (Nat×Nat)) :=
  (xs.map fun x => max x.1 x.2).prod
def sumsProduct (xs : List (Nat×Nat)) :=
  (xs.map fun x => x.1+x.2).prod

theorem grouped_oracle (xs : List (Nat×Nat)) : bestProduct xs ≤ sumsProduct xs := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    simp only [bestProduct,sumsProduct,List.map_cons,List.prod_cons] at ih ⊢
    exact Nat.mul_le_mul (by omega) ih

def step (weight raw : Nat) (h : Int) (bit : Bool) :=
  let child:=SupportExtent.odds raw h
  (forecast weight raw child,posterior weight raw child bit)

theorem neutral_posterior {w p : Nat} (inside : 0<w ∧ w<weights) (valid : p<grid) (b : Bool) :
    posterior w p p b=w := by
  have u0 : 0<unit p ∧ unit p<grid := by unfold unit grid at *;omega
  have v : 0<charge (unit p) b := by cases b <;> simp [charge] <;> omega
  have eq : mixture w (charge (unit p) b) (charge (unit p) b)=weights*charge (unit p) b := by
    unfold mixture; rw [← Nat.add_mul];congr 1;omega
  have wp : 0<weights*charge (unit p) b := Nat.mul_pos (by decide) v
  have short : (weights*charge (unit p) b)/2<weights*charge (unit p) b := by omega
  simp only [posterior,roundDiv,eq]
  rw [show w*charge (unit p) b*weights=(weights*charge (unit p) b)*w by ac_rfl]
  rw [Nat.mul_add_div wp,Nat.div_eq_of_lt short];omega

end TSPred.TemporalMixture
