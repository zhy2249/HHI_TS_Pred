module
public import TSPred.LastMagnitude

/-! The X group is complete when the first Y groupPrefix bin is read. No X suffix is
    observable yet. For each Y threshold k the class is the *group* comparison.
    This applies to the transmitted (possibly reverse) coordinates. -/
@[expose] public section
namespace TSPred.Endpoint
open TSPred.LastMagnitude

def groupPrefix (maxGroup pos : Nat) := List.replicate pos true ++ (if pos<maxGroup then [false] else [])

def cross (x k : Nat) := decide (k<x)
def status (x k : Nat) := if x<k then 0 else if x=k then 1 else 2

def decodePrefix : List Bool → Nat
  | true::xs => 1+decodePrefix xs
  | _ => 0

theorem read_transmitted (lim x : Nat) (fits : x ≤ lim) : decodePrefix (groupPrefix lim x) = x := by
  induction x generalizing lim with
  | zero => by_cases h : 0<lim <;> simp [groupPrefix,h,decodePrefix]
  | succ x ih =>
    by_cases full : x+1=lim
    · subst lim
      have h:=ih x (by omega)
      simp [groupPrefix] at h
      simp [groupPrefix,List.replicate_succ,decodePrefix,h,Nat.add_comm]
    · have h:=ih (lim-1) (by omega)
      have less : x<lim-1 := by omega
      simp [groupPrefix,less] at h
      simp [groupPrefix,show x+1<lim by omega,List.replicate_succ,decodePrefix,h,Nat.add_comm]

theorem class_available (lim x k : Nat) (legal : x ≤ lim) :
    cross (decodePrefix (groupPrefix lim x)) k = cross x k := by rw [read_transmitted _ _ legal]

theorem status_available (lim x k : Nat) (legal : x ≤ lim) :
    status (decodePrefix (groupPrefix lim x)) k = status x k := by rw [read_transmitted _ _ legal]

/-- Two latent scales, with the weights already conditioned on being at risk at k.
    Given the scale the two coordinates are independent. This is a testable
    mechanism for positive dependence, not a prediction of the sign on all data. -/
theorem joint_covariance (w v x0 x1 y0 y1 : Rat) :
    (w+v)*(w*x0*y0+v*x1*y1)-(w*x0+v*x1)*(w*y0+v*y1) =
       w*v*(x1-x0)*(y1-y0) := by grind

/-- On observed counts, the conditional success-rate comparison can be verified
    before dividing by either population. -/
theorem count_difference (n00 n01 n10 n11 : Int) :
    n11*(n00+n01)-n01*(n10+n11)=n11*n00-n01*n10 := by grind

end TSPred.Endpoint
