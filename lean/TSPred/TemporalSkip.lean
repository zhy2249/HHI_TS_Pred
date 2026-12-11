module
public import TSPred.TemporalMixture
@[expose] public section
namespace TSPred.TemporalSkip

/-- Count-weighted next skip probability in the three disjoint previous states:
    transmitted skip, neither transmitted skip nor coded magnitude, coded magnitude. -/
def mass (s u r ps pu pr : Rat) := s*ps+u*pu+r*pr

theorem decomposition (s u r ps pu pr : Rat) :
  mass s u r ps pu pr=(s+u+r)*pu+s*(ps-pu)+r*(pr-pu) := by unfold mass;grind

theorem refine_empty (a b r n ps pu pr : Rat) :
  mass a (n-r-a) r ps pu pr-mass b (n-r-b) r ps pu pr=(a-b)*(ps-pu) := by unfold mass;grind

theorem monotone {a b r n ps pu pr : Rat} (share : b≤a) (persistence : pu≤ps) :
  mass b (n-r-b) r ps pu pr≤mass a (n-r-a) r ps pu pr := by
  have h:=Rat.mul_nonneg (by grind : 0≤a-b) (by grind : 0≤ps-pu)
  have e:=refine_empty a b r n ps pu pr
  grind

/-- Counting the true skip and nonzero flags cannot exceed the number of
    grid sites when they are disjoint at each site. -/
def hits (xs : List (Bool×Bool)) (first : Bool) :=
  (xs.filter fun p=> if first then p.1 else p.2).length

theorem disjoint_count (xs : List (Bool×Bool)) (valid : ∀ p∈xs, ¬(p.1=true ∧ p.2=true)) :
    hits xs true+hits xs false≤xs.length := by
  induction xs with
  | nil => decide
  | cons p xs ih =>
    have tail:=ih (fun q h=>valid q (List.mem_cons_of_mem _ h))
    have here:=valid p (by simp)
    rcases p with ⟨a,b⟩
    cases a <;> cases b <;> simp_all [hits,List.filter_cons] <;> omega

end TSPred.TemporalSkip
