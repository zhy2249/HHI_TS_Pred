module
public import TSPred.EndpointScale
public import TSPred.NearResidual
@[expose] public section
namespace TSPred.SilentTrials
open ExposureShift (Moments observe cov norm applyShift)
open PrefixInnovation (objective)

/-- A negative mask is an absent side. Otherwise bits 0/1 encode
    no nonzero magnitude at the near/far end of a causal border. -/
def has (a : Int) : Nat := if a < 0 then 0 else 1
def far (a : Int) : Nat := if a < 0 then 0 else a.toNat / 2 % 2
def zero (l t : Int) := NearResidual.near l + NearResidual.near t
def sides (l t : Int) := has l + has t
def trials (l t : Int) (k : Nat) := sides l t - k
def excess (l t : Int) (k : Nat) := zero l t - k

theorem bounded (l t : Int) (k : Nat) :
    excess l t k ≤ trials l t k ∧ trials l t k ≤ 2 ∧ far l + far t ≤ 2 := by
  unfold excess trials sides zero has NearResidual.near far
  by_cases x : l<0 <;> by_cases y : t<0 <;> simp [x,y] <;> omega

/-- When the skip votes are a subset of near silent sites, the
    remaining sites partition exactly into silent and active trials. -/
theorem partition (l t : Int) (k : Nat) (ok : k ≤ zero l t) :
    trials l t k = excess l t k + (sides l t - zero l t) := by
  have n:=bounded l t 0
  unfold excess trials at *
  omega

/-- Arm 0 ignores opportunity count. Arm 1 conditions on the number
    of non-skip neighbours. Arm 2 matches available sides, native
    skip votes and the *exact* far silence count. Code 0 bypasses. -/
def cell (arm : Nat) (l t : Int) (k : Nat) :=
  if k > zero l t then 0
  else if arm=0 then 1
  else if trials l t k=0 then 0
  else if arm=1 then trials l t k
  else 1 + 9 * trials l t k + 3*k + far l + far t

theorem cellBound (arm : Nat) (l t : Int) (k : Nat) (hk : k≤2) :
    cell arm l t k < 28 := by
  have := bounded l t k
  unfold cell
  repeat' first | omega | split

theorem matched (l t a b : Int) (k i : Nat) (hk : k≤2) (hi : i≤2)
    (same : cell 2 l t k=cell 2 a b i) (pos : 0<cell 2 l t k) :
    k=i ∧ sides l t=sides a b ∧ far l+far t=far a+far b := by
  have b₁ := bounded l t k
  have b₂ := bounded a b i
  simp only [cell, show (2:Nat)≠0 by decide, show (2:Nat)≠1 by decide, ↓reduceIte] at same pos
  unfold trials at *
  split at same <;> split at same <;> grind

/-- With k and the far endpoint votes fixed, the R86 vote
    discrepancy is identical. Only the near-end silence can vary. -/
theorem contrast (l t a b : Int) (k i : Nat) (hk : k≤2) (hi : i≤2)
    (same : cell 2 l t k=cell 2 a b i) (pos : 0<cell 2 l t k) :
    (far l:Int)+far t-k=(far a:Int)+far b-i ∧
    (excess l t k:Int)-excess a b i=(zero l t:Int)-zero a b := by
  obtain ⟨h,_,f⟩:=matched l t a b k i hk hi same pos
  have x : k≤zero l t := by
    by_cases bad : k>zero l t
    · simp [cell,bad] at pos
    omega
  have y : i≤zero a b := by
    by_cases bad : i>zero a b
    · rw [same] at pos
      simp [cell,bad] at pos
    omega
  unfold excess
  omega

def record (a : Moments) (e j y : Nat) :=
  let p := 2*(j:Int)+1
  observe a (64*(e:Int)) (p*(1024-p)) (1024*(y:Int)-p)

/-- Remove any stratum-wide offset in the first-order response.
    This includes different offsets for each far/skip count pair. -/
def shifted (a : Moments) (d : Int) := {a with r:=a.r+d*a.w,t:=a.t+d*a.h}

theorem cancel (a : Moments) (d : Int) :
    cov (shifted a d)=cov a ∧ norm (shifted a d)=norm a :=
  ⟨ExposureShift.nuisance a d,rfl⟩

def sumU (xs : List Moments) := (xs.map cov).sum
def sumV (xs : List Moments) := (xs.map norm).sum
def loss (xs : List Moments) (k : Int) := (xs.map fun s => objective (cov s) (norm s) k).sum

theorem pooled (xs : List Moments) (k : Int) :
    loss xs k=objective (sumU xs) (sumV xs) k := by
  induction xs with
  | nil => simp [loss,sumU,sumV,objective]
  | cons a xs ih =>
    simp only [loss,sumU,sumV,List.map_cons,List.sum_cons] at *
    rw [ih,PrefixInnovation.additive]

theorem best (xs : List Moments) (k z : Int)
    (cert : PrefixInnovation.certificate (sumU xs) (sumV xs) k) :
    loss xs k ≤ loss xs z := by
  rw [pooled,pooled]
  exact PrefixInnovation.optimum cert z

/-- Fixed training centers, no label consumed at prediction time.
    Zero within-cell variance gives the unchanged R131 row. -/
def center (a : Moments) := (a.h+a.w/2)/a.w
def row (a : Moments) (k : Int) (e j : Nat) :=
  if norm a ≤ 0 then j else applyShift j k (64*(e:Int)-center a)

theorem safe (a : Moments) (k : Int) (e j : Nat)
    (hj : j<512) (he : e≤2) (hk : -2^24≤k ∧ k≤2^24)
    (hc : 0≤center a ∧ center a≤128) :
    row a k e j<512 := by
  unfold row
  split
  · exact hj
  · by_cases h : 0≤k
    · exact (ExposureShift.legal _ _ _ hj ⟨h,hk.2⟩ (by omega)).1
    · have neg (x : Int) : applyShift j k x=applyShift j (-k) (-x) := by
        simp only [applyShift,Int.neg_mul_neg]
      rw [neg]
      exact (ExposureShift.legal _ _ _ hj (by omega) (by omega)).1

end TSPred.SilentTrials
