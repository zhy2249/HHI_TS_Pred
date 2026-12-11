module
public import TSPred.SupportExtent
@[expose] public section
namespace TSPred.ComponentSupport

/-- Under a shared binary activity class and conditional independence, the
    covariance between two components' threshold events has this exact form. -/
theorem latent (p a b c d : Rat) :
    p*a*c+(1-p)*b*d-(p*a+(1-p)*b)*(p*c+(1-p)*d)=p*(1-p)*(a-b)*(c-d) := by grind

/-- The normalized luma phase at the centre of two consecutive samples equals
    the chroma phase at the same frequency index on the coextensive block. -/
theorem paired_phase (j u : Nat) :
    u*((2*(2*j)+1)+(2*(2*j+1)+1))=4*u*(2*j+1) := by grind

inductive View where
  | missing
  | absent
  | decoded (level : Nat)
  | frontier (index last : Nat)
deriving DecidableEq,Repr

/-- -1 unknown, 0 known not to exceed threshold, 1 known to exceed it.
    An as-yet unsent nonzero at its last position only certifies threshold 0. -/
def observation (threshold : Nat) : View → Int
  | .missing=> -1
  | .absent=>0
  | .decoded a=>if threshold<a then 1 else 0
  | .frontier i l=>if l<i then 0 else if i=l && threshold=0 then 1 else -1

def agrees (q : Nat) (i l : Nat) := (l<i → q=0) ∧ (i=l → 0<q)
theorem sound (q t i l : Nat) (h : agrees q i l) :
    (observation t (.frontier i l)=1 → t<q) ∧ (observation t (.frontier i l)=0 → q≤t) := by
  simp only [observation]
  unfold agrees at h
  by_cases late : l<i
  · simp [late,h.1 late]
  · by_cases same : i=l
    · by_cases one : t=0 <;> simp [late,same,one] <;> omega
    · simp [late,same]

def group (valid coded zeros yes : Nat) := 9*(3*(valid-1)+coded)+3*yes+zeros

theorem cell (n c z s : Nat) (paired : 0<n ∧ n≤2) (flags : c≤n) (known : z+s≤n) :
    group n c z s < 54 := by unfold group;omega

end TSPred.ComponentSupport
