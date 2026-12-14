module
public import TSPred.SilentTrials
@[expose] public section
namespace TSPred.BorderMatch
open SilentTrials

/-- For each side let N, F mean that the near/far residual
    amplitude byte is zero. Missing sides contribute no match. -/
def agree (n f : Int) : Nat :=
  if n<0 ∨ f<0 then 0 else (decide (NearResidual.near n=far f)).toNat

def along (l t : Int) := agree l l + agree t t
def swapped (l t : Int) :=
  if l<0 ∨ t<0 then along l t else agree l t + agree t l

def feature (arm : Nat) (l t : Int) :=
  if arm=0 then along l t else if arm=1 then swapped l t
  else (along l t+swapped l t)/2

/-- Exact odds change for a symmetric two-state transition at fixed
    far counts. Conditional on the current skip label, each valid
    side retains its state with probability r/d, independently.
    The event of a specified near pattern has this likelihood. -/
def likelihood (r d n a : Nat) := r^a * (d-r)^(n-a)

theorem ratio (r d n a : Nat) (ha : a<n) :
    likelihood r d n (a+1) * (d-r) = likelihood r d n a * r := by
  have h : n-a=n-(a+1)+1 := by omega
  unfold likelihood
  rw [h,Nat.pow_succ,Nat.pow_succ]
  ac_rfl

theorem better (p q d n a : Nat) (ha : a<n) (hp : p≤d) (hq : q≤p) :
    likelihood p d n a * likelihood q d n (a+1) ≤
    likelihood p d n (a+1) * likelihood q d n a := by
  have x:=Nat.mul_le_mul hq (show d-p≤d-q by omega)
  have h : n-a=n-(a+1)+1 := by omega
  have z:=Nat.mul_le_mul_left (p^a*q^a*(d-p)^(n-(a+1))*(d-q)^(n-(a+1))) x
  unfold likelihood
  rw [h,Nat.pow_succ,Nat.pow_succ,Nat.pow_succ,Nat.pow_succ]
  simpa only [Nat.mul_assoc,Nat.mul_left_comm,Nat.mul_comm] using z

/-- A value in 0..3 is the packed two-end support record. -/
def unpack (m : Fin 5) : Int := if m.val=4 then -1 else m.val

/-- Averaging over both side permutations loses no half tick. With
    two sides its slope in the near count changes sign at one far
    vote. Only mixed pairs can retain orientation information. -/
theorem exact : ∀ a b : Fin 5,
    let l:=unpack a
    let t:=unpack b
    let n:=zero l t
    let f:=far l+far t
    let mean:=feature 2 l t
    along l t ≤ 2 ∧ swapped l t ≤ 2 ∧ 2*mean=along l t+swapped l t ∧
    (sides l t=2 → mean=(if f=0 then 2-n else if f=1 then 1 else n)) ∧
    (along l t≠swapped l t → sides l t=2 ∧ n=1 ∧ f=1) := by decide

theorem pack (x : Int) (h : -1≤x ∧ x≤3) : ∃ a, unpack a=x := by
  by_cases pos : x<0
  · exact ⟨4,by simp [unpack];omega⟩
  · refine ⟨⟨x.toNat,by omega⟩,?_⟩
    simp [unpack,show x.toNat≠4 by omega]
    omega

theorem legal (i : Nat) (l t : Int) (a : -1≤l ∧ l≤3) (b : -1≤t ∧ t≤3) :
    feature i l t ≤ 2 := by
  obtain ⟨s,rfl⟩:=pack l a
  obtain ⟨u,rfl⟩:=pack t b
  have h:=exact s u
  simp only at h
  unfold feature
  split <;> first | omega | split <;> omega

end TSPred.BorderMatch
