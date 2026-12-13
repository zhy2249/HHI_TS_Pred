module
public import TSPred.PrefixInnovation
@[expose] public section
namespace TSPred.StoppedInnovation
open PrefixInnovation

/-- The count still advances. Only the score is stopped at and including
    the first explicitly observed 1. The inferred last coefficient has
    no later explicit symbol in this CG. -/
def update (s : State) (e : Event) : State :=
  if s.hits=0 then advance s e else { s with hits:=s.hits+e.bit.toNat }

theorem unchanged (s : State) (xs : List Event) (h : s.hits≠0) :
    (xs.foldl update s).score=s.score ∧
    (xs.foldl update s).hits=(xs.foldl advance s).hits := by
  have hit (t : State) (e : Event) : (update t e).hits=t.hits+e.bit.toNat := by
    unfold update advance
    split <;> rfl
  induction xs generalizing s with
  | nil => simp
  | cons e xs ih =>
    rw [List.foldl_cons,List.foldl_cons]
    have a:=ih (update s e) (by rw [hit]; omega)
    have b:=(prefixSum (update s e) xs).2
    have c:=(prefixSum (advance s e) xs).2
    rw [hit] at b
    have u : (update s e).score=s.score := by simp [update,h]
    have v : (advance s e).hits=s.hits+e.bit.toNat := rfl
    omega

/-- For zero prefixes followed by a single explicit hit, the score is
    exactly 1024 minus the sum of all R92 midpoint numerators so far. -/
theorem stopped (xs : List Event) (e : Event) (ys : List Event)
    (zero : ∀ x ∈ xs, x.bit=false) (one : e.bit=true) :
    ((xs++e::ys).foldl update {}).score =
        1024-prob e.j-(xs.map (fun x => prob x.j)).sum := by
  have aux (l : List Event) (h : ∀ x ∈ l, x.bit=false) (s : State) (z : s.hits=0) :
      (l.foldl update s).hits=0 ∧
      (l.foldl update s).score=s.score-(l.map (fun x => prob x.j)).sum := by
    induction l generalizing s with
    | nil => simp [z]
    | cons a l ih =>
      have az:=h a (by simp)
      have b:=ih (fun x hx => h x (by simp [hx])) (update s a) (by simp [update,z,advance,az])
      rw [List.foldl_cons,b.1,b.2]
      simp [update,z,advance,az,residual]
      omega
  have b:=aux xs zero {} rfl
  rw [List.foldl_append,List.foldl_cons]
  have h : (update (xs.foldl update {}) e).hits≠0 := by simp [update,b.1,advance,one]
  rw [(unchanged _ ys h).1]
  simp [update,b.1,b.2,advance,residual,one]
  omega

/-- Exact attribution of the old scalar slope. A is the stopped score
    and B the additional innovations observed since the first hit. -/
theorem split (a b r v : Int) :
    (a+b)*r=a*r+b*r ∧
    (a+b)^2*v=a^2*v+2*a*b*v+b^2*v := by grind

/-- Uniform finite-population hypothesis. At first hit t, a group with
    m+1 hits in n sites has m successes left among n-t. At fixed m
    a later hit weakly increases the next occupancy probability.
    The multiplication is the exact cross product of the two fractions. -/
theorem remaining (n t u m : Nat) (htu : t≤u) (hu : u<n) :
    m*(n-t)-m*(n-u)=m*(u-t) ∧ 0<n-u := by
  have e : n-t=n-u+(u-t) := by omega
  rw [e,Nat.mul_add]
  omega

/-- Compare this effect to changing the total number of hits with
    late evidence. The sign need not persist under heterogeneity. -/
theorem heterogeneous (n t u a b : Int) :
    b*(n-t)-a*(n-u)=a*(u-t)+(b-a)*(n-t) := by grind

theorem stableRow (s : State) (xs : List Event) (j k : Int) (h : s.hits≠0) :
    target (xs.foldl update s) j k=target s j k := by
  have b:=unchanged s xs h
  have c:=(prefixSum s xs).2
  have p : (xs.foldl update s).hits≠0 := by omega
  simp [target,shift,h,p,b.1]

end TSPred.StoppedInnovation
