module
public import TSPred.SuffixPool
public import TSPred.EdgeEvidence
@[expose] public section
namespace TSPred.NearResidual

/-- A missing boundary contributes no votes. Otherwise bit 0 of its
    record says that the entire near-end residual byte is zero. -/
def near (mask : Int) : Nat := if mask<0 then 0 else mask.toNat%2
def group (left top : Int) (k : Nat) : Nat :=
  if k≤near left+near top then 3-(near left+near top-k) else 0

theorem bit (s : Int) : near s≤1 := by unfold near;split <;> omega

theorem legal (l t : Int) (k : Nat) : group l t k≤3 := by
  unfold group
  split <;> omega

theorem symmetric (l t : Int) (k : Nat) : group l t k=group t l k := by
  unfold group
  rw [Nat.add_comm (near l)]

/-- If both native skip neighbours imply a zero byte, the difference
    counts the two additional silent neighbours. If this local condition
    fails the semantic interpretation is not used as an invariant. -/
theorem difference (l t : Int) (a b : Nat) (x : a≤near l) (y : b≤near t) :
    1≤group l t (a+b) ∧
    3-group l t (a+b)=(near l-a)+(near t-b) := by
  have p:=bit l
  have q:=bit t
  unfold group
  split <;> omega

/-- Fixed native context. Replacing one unsilenced neighbour with
    one silent neighbour tilts high-quiet odds by b versus a. When
    the latter state favours current skip, the posterior shift has
    the same sign. This is a model for testing, not an unconditional
    statement about the true selected mode. -/
theorem reweight (l h a b x y : Int) :
    (l*a*x+h*b*y)*(l+h)-(l*x+h*y)*(l*a+h*b)=l*h*(b-a)*(y-x) := by grind

theorem monotone (l h a b x y : Int) (hl : 0≤l) (hh : 0≤h) (order : a≤b) (quiet : x≤y) :
    (l*x+h*y)*(l*a+h*b)≤(l*a*x+h*b*y)*(l+h) := by
  have m:=reweight l h a b x y
  have p:=Int.mul_nonneg (Int.mul_nonneg (Int.mul_nonneg hl hh) (show 0≤b-a by omega))
    (show 0≤y-x by omega)
  omega

/-- Spatial classes may help even if the common calibration improves.
    The fitted ordered grid cannot lose to any common grid coordinate
    on its own proxy training loss. Deployment uses separate Q15 checks. -/
theorem againstCommon (d z : Int) (cs : List SuffixPool.Cell)
    (ok : SuffixPool.certificate d 0 d cs=true) (lo : 0≤z) (hi : z≤d) :
    SuffixPool.loss d cs (cs.map SuffixPool.Cell.x) ≤
    SuffixPool.loss d cs (List.replicate cs.length z) := by
  have h (n : Nat) (a : Int) (hza : z≤a) :
      SuffixPool.ordered a (List.replicate n z)=true := by
    induction n generalizing a with
    | zero => simp [SuffixPool.ordered]
    | succ n ih =>
      rw [List.replicate_succ]
      simp [SuffixPool.ordered,lo,hza,ih z (by omega)]
  exact SuffixPool.pool_optimal d cs _ ok (h _ _ hi) (by simp)

end TSPred.NearResidual
