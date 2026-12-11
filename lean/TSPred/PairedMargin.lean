module
public import TSPred.SignMargin
@[expose] public section
namespace TSPred.PairedMargin

/-- Cost change at the same sample under opposed sign completions. Other
    reconstruction errors cancel. Squared sums are kept before any division. -/
def gap (xs : List Int) := xs.sum.natAbs
def power (xs : List Int) := (xs.map (fun d => d.natAbs^2)).sum
def rationalBucket (a b : Nat) := if a=0 then 0 else 1+15*a/(a+b)
def scaled (a b samples : Nat) := rationalBucket (2*samples*(max a b-min a b)) (a+b+2)
def paired (delta variance : Nat) := rationalBucket (delta^2) variance

theorem bounded {a b : Nat} (pos : 0<b) : rationalBucket a b<16 := by
  unfold rationalBucket;split
  · decide
  · have h : 15*a/(a+b)<15 := (Nat.div_lt_iff_lt_mul (by omega)).mpr (by omega)
    omega

/-- Pairwise dispersion identity supplies the Cauchy bound for the sign-vote
    statistic, including signed per-sample changes. -/
def sqsum (xs : List Int) := (xs.map (fun x => x*x)).sum
def scatter (a : Int) (xs : List Int) := (xs.map (fun b => (a-b)*(a-b))).sum
theorem scatter_formula (a : Int) (xs : List Int) :
    scatter a xs=xs.length*a*a-2*a*xs.sum+sqsum xs := by
  induction xs with
  | nil => simp [scatter,sqsum]
  | cons x xs ih =>
    simp only [scatter,sqsum,List.map_cons,List.sum_cons,List.length_cons,Int.natCast_succ] at ih ⊢
    grind

theorem scatter_pos (a : Int) (xs : List Int) : 0≤scatter a xs := by
  induction xs with
  | nil=>simp [scatter]
  | cons x xs ih=>
    have pos : 0≤(a-x)*(a-x) := by simpa [Int.pow_succ] using Int.sq_nonneg (a-x)
    simp only [scatter,List.map_cons,List.sum_cons] at ih ⊢;omega

theorem cauchy (xs : List Int) : xs.sum*xs.sum ≤ (xs.length:Int)*sqsum xs := by
  induction xs with
  | nil=>simp [sqsum]
  | cons a xs ih=>
    have h:=scatter_pos a xs;rw [scatter_formula] at h
    simp only [sqsum,List.map_cons,List.sum_cons,List.length_cons,Int.natCast_succ] at ih h ⊢
    grind

theorem cancellation (a b x : Int) : (a+x)-(b+x)=a-b := by omega

end TSPred.PairedMargin
