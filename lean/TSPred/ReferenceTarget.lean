module
public import TSPred.ReferenceFeedback
@[expose] public section
namespace TSPred.ReferenceTarget

def delta (x a b : Rat) := (b-x)^2-(a-x)^2

theorem source_correction (target filtered a b : Rat) :
    delta filtered a b=delta target a b+2*(b-a)*(target-filtered) := by unfold delta;grind

/-- For a distribution of future aligned source samples, the cost difference
    depends on its first moment. No independence or zero-error condition is
    used in the identity. -/
theorem future_weight (future : List (Rat×Rat)) (filtered a b : Rat) :
    (future.map (fun v=>v.1*delta v.2 a b)).sum =
    (future.map Prod.fst).sum*delta filtered a b+
    2*(b-a)*((future.map Prod.fst).sum*filtered-(future.map fun v=>v.1*v.2).sum) := by
  induction future with
  | nil=>simp;grind
  | cons x xs ih=>
    simp only [List.map_cons,List.sum_cons,delta] at ih ⊢
    grind

theorem arbitrary_reuse (dr now future weight : Rat) (localGain : dr+now≤0) (protect : future≤0) (nonneg:0≤weight) :
    dr+now+weight*future≤0 := by
  have h:0≤weight*(-future):=Rat.mul_nonneg nonneg (by grind)
  rw [Rat.mul_neg] at h;grind

theorem mixture_bound (a b t : Rat) (ha:a≤0) (hb:b≤0) (bounds:0≤t ∧ t≤1) :
    t*a+(1-t)*b≤0 := by
  have u:=Rat.mul_nonneg bounds.1 (by grind : 0≤ -a)
  have v:=Rat.mul_nonneg (by grind : 0≤1-t) (by grind : 0≤ -b)
  rw [Rat.mul_neg] at u v;grind

end TSPred.ReferenceTarget
