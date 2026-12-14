module
public import TSPred.StrengthLookup
public import TSPred.RootSupport
@[expose] public section
namespace TSPred.RootSufficiency

/-- Neighbour strength may change the odds of an active TU. The
    conditional split of active mass between components is modelled
    separately. A required root or an earlier hit removes all silent
    mass. This does not assume the actual codec has such a factorization. -/
structure Mixture where
  active : Nat
  quiet : Nat

def hit (m : Mixture) (a : Nat) := m.active*a
def miss (m : Mixture) (b d : Nat) (required : Bool) :=
  m.active*b + if required then 0 else m.quiet*d

theorem erased (u v : Mixture) (a b d : Nat) :
    hit u a * miss v b d true = hit v a * miss u b d true := by
  simp [hit,miss]
  grind

theorem remaining (u v : Mixture) (a b d : Nat) :
    hit u a * miss v b d false + a*d*v.active*u.quiet =
    hit v a * miss u b d false + a*d*u.active*v.quiet := by
  simp [hit,miss]
  grind

theorem order (u v : Mixture) (a b d : Nat) (h : v.active*u.quiet≤u.active*v.quiet) :
    hit v a * miss u b d false ≤ hit u a * miss v b d false := by
  have e:=remaining u v a b d
  have x:=Nat.mul_le_mul_left (a*d) h
  rw [← Nat.mul_assoc,← Nat.mul_assoc] at x
  omega

/-- If the active composition changes too, even a guaranteed root can
    retain information about the next component. -/
theorem counterexample :
    let m:Mixture:=⟨1,1⟩
    hit m 2 * miss m 2 3 true > hit m 1 * miss m 1 3 true := by decide

def group (i : RootSupport.Input) :=
  if i.sliceI then 10 + i.c + (if i.c=2 then i.prior.toNat else 0)
  else TSPred.ConditionalSupport.key (RootSupport.family i) (RootSupport.stage i)

def known (i : RootSupport.Input) := (!i.sliceI && !i.intra) || i.prior
def keep (g : Nat) := decide (g=0 ∨ g=2 ∨ g=3 ∨ g=10 ∨ g=11 ∨ g=12)

/-- For a dual-tree I slice, Y never has earlier chroma in the same
    TU. In a single-tree slice pass the prefix explicitly. Cb is first. -/
theorem eligible (i : RootSupport.Input) (c : i.c<3)
    (pb : i.sliceI=false → RootSupport.eligible i=true)
    (start : i.c=1 → i.prior=false) (dual : i.sliceI=true → i.c=0 → i.prior=false) :
    keep (group i) = !known i := by
  unfold keep group known ConditionalSupport.key RootSupport.family RootSupport.stage
  cases hi : i.sliceI <;> cases ip : i.intra <;> cases pr : i.prior <;>
    simp [hi,ip,pr] at * <;> grind

def apply (g slot j : Nat) (row : Nat→Nat→Nat→Nat) :=
  if keep g then row g slot j else j

theorem preserves (g k j : Nat) (tab : Nat→Nat→Nat→Nat)
    (h : ∀ x y z, z<512 → tab x y z<512) (hj : j<512) :
    apply g k j tab < 512 := by
  unfold apply
  split
  · exact h _ _ _ hj
  · exact hj

theorem onlyNine (g k j : Nat) (tab : Nat→Nat→Nat→Nat)
    (shape : tab g k j≠j → g=0 ∨ g=2 ∨ g=3 ∨ g=9 ∨ g=10 ∨ g=12)
    (changed : apply g k j tab≠tab g k j) :
    g=9 ∧ apply g k j tab=j := by
  unfold apply keep at *
  grind

end TSPred.RootSufficiency
