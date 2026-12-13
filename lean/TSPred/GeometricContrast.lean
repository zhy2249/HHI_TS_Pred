module
public import TSPred.OriginContrast
public import TSPred.MatchedArea
@[expose] public section
namespace TSPred.GeometricContrast

/-- The two learned odds u/v, x/y share a nuisance multiplier s/t.
    Only their relative tilt survives the cross-product. -/
theorem cancel_intercept (s t u v x y : Nat) :
    ((s*u)*(t*y))*(v*x) = ((t*v)*(s*x))*(u*y) := by ac_rfl

/-- For the first diagonal class, exchanging the common log bias for
    shifts a and b subject to a+2b=0 gives the unique area-preserving
    split of the log contrast a-b=c on one origin and two axis sites. -/
theorem split (a b c : Rat) :
    a+2*b=0 ∧ a-b=c ↔ a=2*c/3 ∧ b= -c/3 := by grind

def factors (a b : Nat) (origin : Bool) :=
  if origin then (a*a,b*b) else (b,a)

/-- Cubed multipliers for the origin and either adjacent site. In the
    ratio 1:2 their product is one, while their contrast remains A/B. -/
theorem normalized (a b : Nat) (ha : 0<a) (hb : 0<b) :
    let d:=factors a b true
    let e:=factors a b false
    0<d.2 ∧ 0<e.2 ∧ d.1*e.1^2=d.2*e.2^2 ∧ d.1*e.2*b^3=d.2*e.1*a^3 := by
  simp only [factors,↓reduceIte,Bool.false_eq_true]
  exact ⟨Nat.mul_pos hb hb,ha,by grind,by grind⟩

def passes (u v j q : Nat) := v*((1023-2*j)*q)^3 ≤ u*((2*j+1)*(512-q))^3

theorem nested (u v j r k : Nat) (h : r≤k) (known : passes u v j k) : passes u v j r := by
  have lt:=Nat.mul_le_mul_left v (Nat.pow_le_pow_left (Nat.mul_le_mul_left (1023-2*j) h) 3)
  have rt:=Nat.mul_le_mul_left u (Nat.pow_le_pow_left (Nat.mul_le_mul_left (2*j+1) (show 512-k≤512-r by omega)) 3)
  exact Nat.le_trans lt (Nat.le_trans known rt)

def check (a b : Nat) (origin : Bool) (j q : Nat) : Bool :=
  let (u,v):=factors a b origin
  decide (q<512 ∧ v*((1023-2*j)*q)^3 ≤ u*((2*j+1)*(512-q))^3 ∧
          v*((1023-2*j)*(q+1))^3 > u*((2*j+1)*(512-(q+1)))^3)

theorem unique (a b : Nat) (o : Bool) (j q r : Nat)
    (left : check a b o j q) (right : check a b o j r) : q=r := by
  have unpack (p : Nat) (h : check a b o j p) :
      passes (factors a b o).1 (factors a b o).2 j p ∧
      ¬ passes (factors a b o).1 (factors a b o).2 j (p+1) := by
    simp only [check,decide_eq_true_eq] at h
    exact ⟨h.2.1,Nat.not_le.mpr h.2.2⟩
  have x:=unpack q left
  have y:=unpack r right
  by_cases lt : q<r
  · exact False.elim (x.2 (nested _ _ _ (q+1) r (by omega) y.1))
  by_cases gt : r<q
  · exact False.elim (y.2 (nested _ _ _ (r+1) q (by omega) x.1))
  omega

end TSPred.GeometricContrast
