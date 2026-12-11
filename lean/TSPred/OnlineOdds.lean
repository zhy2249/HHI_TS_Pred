module
public import TSPred.AreaEvidence
@[expose] public section
namespace TSPred.OnlineOdds

def offsets : List Int := [0,-32,32,-64,64,-128,128]

/-- Integer Q24 approximation to 2^(-d/32768) relative to the leading expert. -/
def scaled (mantissa : Nat→Nat) (d : Nat) :=
  if d≥25*32768 then 0 else
    let k:=(d+128)/256
    let octave:=(k+127)/128
    let value:=mantissa ((128-k%128)%128)
    if octave=0 then value else (value+2^(octave-1))/2^octave

def denom (xs : List (Nat×Nat)) := (xs.map Prod.fst).sum
def numer (xs : List (Nat×Nat)) := (xs.map fun p=>p.1*p.2).sum

theorem numerator_bound (xs : List (Nat×Nat)) (high : Nat) (within : ∀ x∈xs, x.2≤high) :
     numer xs≤denom xs*high := by
  induction xs with
  | nil => simp [numer,denom]
  | cons p ps ih =>
    have a:=Nat.mul_le_mul_left p.1 (within p (by simp))
    have b:=ih (fun x hx=>within x (List.mem_cons_of_mem _ hx))
    simp only [numer,denom,List.map_cons,List.sum_cons,Nat.add_mul] at a b ⊢;omega

def weighted (xs : List (Nat×Nat)) := (numer xs+denom xs/2)/denom xs

theorem weighted_valid (xs : List (Nat×Nat)) (nonempty : 0<denom xs) (bound : ∀ x∈xs, x.2≤32767) :
    weighted xs<32768 := by
  have h:=numerator_bound xs 32767 bound
  unfold weighted
  apply (Nat.div_lt_iff_lt_mul nonempty).mpr
  omega

def prediction (mantissa : Nat→Nat) (scores : List Int) (row : Nat) :=
  let models:=scores.zip offsets
  let high:=scores.foldl max 0
  weighted (models.map fun p=>
    (scaled mantissa (high-p.1).toNat,64*((SupportExtent.odds (64*row+32) p.2)/64)+32))

/-- After any history the mass of the equal-prior mixture is the sum of the
    individual likelihoods divided by their initial count. No endpoint
    independence between experts, gates or pictures is required. -/
theorem path_lower (paths : List Nat) (p : Nat) (h : p∈paths) : p≤paths.sum := by
  induction paths with
  | nil => simp at h
  | cons a as ih =>
    cases List.mem_cons.mp h with
    | inl he => subst p;simp
    | inr hm => have bound:=ih hm;simp;omega

end TSPred.OnlineOdds
