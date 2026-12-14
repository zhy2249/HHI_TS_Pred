module
public import TSPred.RankBounds
public import TSPred.StrongNeighbour
@[expose] public section
namespace TSPred.SignedRank
open RankBounds

/-- The history contains the signed first-pass level for an internal
    neighbour and the final coefficient across a group boundary. Only
    sign and nonzero status enter the orientation decision. -/
def direction (x : Int) : Int := if x<0 then -1 else if x=0 then 0 else 1
def orientation (a b : Int) (negative : Bool) : Nat :=
  let total:=direction a + direction b
  if total=0 then 0 else if (decide (total<0))=negative then 1 else 2

def signedLevel (n : Bool) (m : Nat) : Int := if n then -(m:Int) else m

def firstPass (n : Bool) (r : Nat) :=
  if r=0 then (0:Int) else signedLevel n (1+large r+parity r)

theorem signOnly (n : Bool) (u v : Nat) (a : 0<u) (b : 0<v) :
    direction (signedLevel n u)=direction (signedLevel n v) := by
  unfold signedLevel direction
  cases n <;> grind

theorem actualSign (n : Bool) (p x : Nat) :
    direction (firstPass n (rank p x))=direction (signedLevel n x) := by
  by_cases z : x=0
  · subst x
    simp [firstPass,rank,signedLevel]
  · have hn : rank p x≠0 := by unfold rank;grind
    simp only [firstPass,ite_eq_right hn]
    exact signOnly _ _ _ (by omega) (by omega)

theorem causal (a b x y : Int) (n : Bool) (l : direction a=direction x)
    (r : direction b=direction y) : orientation a b n=orientation x y n := by
  simp [orientation,l,r]

theorem conflict (a b : Int) (n : Bool) (h : direction a= -direction b) :
    orientation a b n=0 := by
  have zero : direction a+direction b=0 := by omega
  simp [orientation,zero]

def key (prior : Nat) (a b : Int) (negative : Bool) :=
  let o:=orientation a b negative
  if o=0 then 0 else 2*prior+o

theorem legalKey (s : Nat) (a b : Int) (n : Bool) (h : s≤2) : key s a b n<7 := by
  unfold key orientation
  grind

/-- d scales a positive magnitude to the model grid, u is the predicted
    absolute location. For signed Laplace tails the log likelihood ratio
    is proportional to this distance difference. -/
def gap (x u : Nat) := (x+u)-(max x u-min x u)
theorem plateau (x u : Nat) : gap x u=2*min x u := by unfold gap;omega

/-- Use a rational base A/B ≥ 1, common denominator B^(2u).
    Arbitrary anti-aligned prior weights can carry a point mass at
    the predicted magnitude. -/
def boost (A B d u x : Nat) :=
  A^(gap (d*x) u)*B^(2*u-gap (d*x) u)

theorem ceiling (A B d u x : Nat) (h : B≤A) : boost A B d u x ≤ A^(2*u) := by
  have bound : gap (d*x) u≤2*u := by rw [plateau];omega
  have step:=Nat.mul_le_mul_left (A^(gap (d*x) u))
       (Nat.pow_le_pow_left h (2*u-gap (d*x) u))
  unfold boost
  rw [← Nat.pow_add,Nat.add_sub_of_le bound] at step
  exact step

theorem peak (A B d u p : Nat) (h : u≤d*p) : boost A B d u p=A^(2*u) := by
  simp [boost,plateau,Nat.min_eq_right h]

def odds (f : Nat→Nat) (p : Nat) (xs : List Nat) :=
  ((xs.map (fun x=>if 1<rank p x then f x else 0)).sum,
   (xs.map (fun x=>if rank p x=1 then f x else 0)).sum)

theorem scaled (f : Nat→Nat) (p : Nat) (xs : List Nat) (A B d u : Nat)
    (ab : B≤A) (loc : u≤d*max 1 p) :
    let a:=odds (fun x=>f x*boost A B d u x) p xs
    let b:=odds f p xs
    a.1≤b.1*A^(2*u) ∧ a.2=b.2*A^(2*u) := by
  induction xs with
  | nil => simp [odds]
  | cons x xs ih =>
    simp only [odds,List.map_cons,List.sum_cons,Nat.add_mul] at ih ⊢
    constructor
    · apply Nat.add_le_add _ ih.1
      split
      · exact Nat.mul_le_mul_left _ (ceiling A B d u x ab)
      · simp
    · rw [ih.2]
      split
      · rename_i h
        have pos : 0<x := by unfold rank at h;grind
        have eq:=(unit p x pos).mp h
        rw [eq,peak A B d u (max 1 p) loc]
      · simp

/-- Under the common orientation model, alignment cannot increase
    the conditional gt1 odds. This is a mass statement for fixed p. -/
theorem ordered (f : Nat→Nat) (p : Nat) (xs : List Nat) (A B d u : Nat)
    (ab : B≤A) (loc : u≤d*max 1 p) :
    let a:=odds (fun x=>f x*boost A B d u x) p xs
    let b:=odds f p xs
    a.1*b.2 ≤ b.1*a.2 := by
  have h:=scaled f p xs A B d u ab loc
  dsimp only at h ⊢
  rw [h.2,← Nat.mul_assoc,Nat.mul_right_comm _ (odds f p xs).2]
  exact Nat.mul_le_mul_right _ h.1

theorem flat (A B d u x : Nat) (h : u≤d) (p : 1≤x) :
    boost A B d u x=A^(2*u) := peak _ _ _ _ _ (by
      have := Nat.mul_le_mul_left d p
      omega)

theorem overshoot : boost 2 1 1 2 2 > boost 2 1 1 2 1 := by decide

/-- At p=1, location two exceeds the predicted magnitude. On the
    two-point uniform reference, alignment raises the gt1 odds. -/
theorem reversal :
    let a:=odds (boost 2 1 1 2) 1 [1,2]
    let b:=odds (fun _ => 1) 1 [1,2]
    a.1*b.2>b.1*a.2 := by decide

theorem neutralWhenSmall (f : Nat→Nat) (p : Nat) (xs : List Nat) (A B d u : Nat)
    (loc : u≤d) :
    let a:=odds (fun x=>f x*boost A B d u x) p xs
    let b:=odds f p xs
    a.1=b.1*A^(2*u) ∧ a.2=b.2*A^(2*u) := by
  induction xs with
  | nil => simp [odds]
  | cons x xs ih =>
    simp only [odds,List.map_cons,List.sum_cons,Nat.add_mul] at ih ⊢
    rw [ih.1,ih.2]
    by_cases hx : x=0
    · simp [hx,rank]
    · rw [flat A B d u x loc (by omega)]
      constructor <;> split <;> simp

def multiplier (positive negative : StrongNeighbour.Votes) (o : Nat) :=
  StrongNeighbour.law positive negative 1 (o-1)

theorem signLaw (positive negative : StrongNeighbour.Votes)
    (h : negative.a*positive.b ≤ positive.a*negative.b) :
    let a:=multiplier positive negative 1
    let b:=multiplier positive negative 2
    a.up≤a.down ∧ b.down≤b.up := by
  simp [multiplier,StrongNeighbour.law,StrongNeighbour.independent,
        StrongNeighbour.total,StrongNeighbour.correction]
  grind

/-- With no observed disagreement in either population the weight of a
    disagreeing sign is determined by the prior and group totals only.
    The training data cannot estimate the interaction on this cell. -/
theorem emptyMismatch (s x y : Nat) :
    multiplier ⟨s,x⟩ ⟨s,y⟩ 2 = ⟨s*(s+y),s*(s+x)⟩ := by
  simp [multiplier,StrongNeighbour.law,StrongNeighbour.independent,
        StrongNeighbour.total,StrongNeighbour.correction]

end TSPred.SignedRank
