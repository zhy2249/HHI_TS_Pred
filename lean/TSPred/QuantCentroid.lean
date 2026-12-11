module
public import TSPred.InnovationGain
/-! R39: native inverse-quantized transform amplitude of a first nonzero level.
    The arithmetic here is applied after native Quant/DepQuant, not in place of
    their existing nonuniform 64-entry inverse-level interpolation. -/
@[expose] public section
namespace TSPred.QuantCentroid
open TSPred.AmplitudeCentroid TSPred.InnovationGain

def rd (source recon rate lambda : Rat) := (source-recon)*(source-recon)+lambda*rate

theorem adjacent (source a b ra rb lambda : Rat) :
    rd source b rb lambda-rd source a ra lambda =
      (b-a)*(a+b-2*source)+lambda*(rb-ra) := by unfold rd;grind

/-- Four times the spacing times the displacement of the midpoint of the two
    RD decision thresholds. This is not a uniform-source assumption about video. -/
theorem midpoint (center step lambda prev next : Rat) (pos : step≠0) :
    4*step*(((center-step/2+lambda*(0-prev)/(2*step))+
              (center+step/2+lambda*(next-0)/(2*step)))/2-center) = lambda*(next-prev) := by
  have non : 2*step≠0 := by grind
  grind

def tilted (lo hi z q k : Int) :=
  if q.natAbs=1 then
    let m:= (z.natAbs : Int)
    let v:=m+round16 (k*m)
    clamp lo hi (if z<0 then -v else v)
  else z

theorem unaffected (lo hi z q k : Int) (other : q.natAbs ≠ 1) : tilted lo hi z q k=z := by
  simp [tilted,other]

theorem baseline (lo hi z q : Int) (legal : lo≤z ∧ z≤hi) : tilted lo hi z q 0=z := by
  unfold tilted clamp round16
  by_cases targeted : q.natAbs=1 <;> simp [targeted] <;> (try split) <;> omega

theorem magnitude_domain (lo hi z q k : Int) (range : lo≤hi) (target : q.natAbs=1) :
    lo≤tilted lo hi z q k ∧ tilted lo hi z q k≤hi := by
  simp only [tilted,target,↓reduceIte,clamp];omega

/-- If the measured spatial perturbation is transported to the filtered picture
    without any change, this is the additional cross term. Real filtering may
    further modify the response; it is measured separately. -/
theorem frozen_filter_gap (o pre post d : Int) :
    delta o post (post+d)-delta o pre (pre+d)=2*d*(post-pre) := by unfold delta square;grind

end TSPred.QuantCentroid
