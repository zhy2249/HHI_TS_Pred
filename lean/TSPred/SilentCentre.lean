module
public import TSPred.SilentExposure
public import TSPred.ExposureShift
@[expose] public section
namespace TSPred.SilentCentre
open ExposureShift

/-- The group key is available before the skip bin. A fresh state per
    picture and distance mode. Non-silent inputs leave the state intact. -/
structure State where
  unit : Centroid := {}
  other : Centroid := {}
  deriving Inhabited

def step (s : State) (g n j : Nat) (k : Int) : State × Nat :=
  if g=0 then (s,j) else
    let c:=if g=1 then s.unit else s.other
    let out:=actual c j (64*n.log2) k
    (if g=1 then {s with unit:=out.1} else {s with other:=out.1},out.2)

theorem noEvidence (s : State) (n j : Nat) (k : Int) :
    step s 0 n j k=(s,j) := by simp [step]

theorem disjoint (s : State) (n j : Nat) (k : Int) :
    (step s 1 n j k).1.other=s.other ∧ (step s 2 n j k).1.unit=s.unit := by
  simp [step]

theorem safe (s : State) (n j g : Nat) (k : Int)
    (bounds : n≤1024) (hj : j<512) (hk : 0≤k ∧ k≤2^24)
    (a : state s.unit) (b : state s.other) :
    let next:=step s g n j k
    state next.1.unit ∧ state next.1.other ∧ next.2<512 := by
  have site:=SilentExposure.logOrder n 1024 bounds
  have lim : (1024:Nat).log2=10 := by decide
  have hx : 64*n.log2≤640 := by omega
  have one (c : Centroid) (h : state c) :
      state (actual c j (64*n.log2) k).1 ∧ (actual c j (64*n.log2) k).2<512 := by
    unfold actual
    split
    · exact ⟨h,hj⟩
    · have v:=boundedVariance j hj
      obtain ⟨p,q,_⟩:=updateBound c _ _ h hx v
      have z:=centered _ _ p q hx
      exact ⟨p,(legal j k _ hj hk z).1⟩
  have l:=one s.unit a
  have r:=one s.other b
  by_cases z : g=0
  · simpa [z,step] using And.intro a (And.intro b hj)
  by_cases u : g=1
  · simpa [u,step] using And.intro l.1 (And.intro b l.2)
  · simpa [z,u,step] using And.intro a r

/-- Calibration diagnostic under the Q10 midpoint hypothesis.
    No assumption of independence across actual events is used in
    the one-step identities. A multi-step variance sum requires
    differences with zero conditional mean. -/
def average (p z o : Int) := (1024-p)*z+p*o
def innovation (p z o y : Int) := (1024*y-p)*(o-z)
def variation (p z o : Int) := p*(1024-p)*(o-z)^2

theorem realized (p z o y : Int) :
    1024*(z+y*(o-z))=average p z o+innovation p z o y := by
  unfold average innovation;grind

theorem centeredUnderModel (p z o : Int) :
    (1024-p)*innovation p z o 0 + p*innovation p z o 1=0 := by
  unfold innovation;grind

theorem predictableVariation (p z o : Int) :
    (1024-p)*(innovation p z o 0)^2+p*(innovation p z o 1)^2 =
      1024*variation p z o := by
  unfold variation innovation;grind

end TSPred.SilentCentre
