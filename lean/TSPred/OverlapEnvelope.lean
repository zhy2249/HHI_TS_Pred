module
public import TSPred.SupportDensity
@[expose] public section
namespace TSPred.OverlapEnvelope
open SupportDensity PrefixInnovation

/-- The four counts are common support, left only, right only, neither.
    No particular spatial correspondence is assumed for the two margins. -/
def feasible (n l r x : Nat) :=
  ∃ a b c : Nat, x+a=l ∧ x+b=r ∧ x+a+b+c=n

theorem sharp (n l r x : Nat) :
    feasible n l r x ↔ l+r-n≤x ∧ x≤min l r := by
  constructor
  · rintro ⟨a,b,c,h,j,k⟩
    omega
  · rintro ⟨h,j⟩
    exact ⟨l-x,r-x,n-(l+r-x),by omega,by omega,by omega⟩

/-- A uniformly chosen reference site hits r of the n labels, and
    summing over the l occupied sites gives l*r incidences. This
    identifies a neutral estimate, not actual motion correspondence. -/
theorem neutral (n l r : Nat) (hl : l≤n) (hr : r≤n) :
    n*(l+r-n) ≤ l*r ∧ l*r ≤ n*min l r := by
  constructor
  · by_cases z : l+r≤n
    · rw [Nat.sub_eq_zero_of_le z]; simp
    · have e : l+r=n+(l+r-n) := by omega
      have a := Nat.mul_le_mul_left r hl
      have id : l*r=n*(l+r-n)+(n-l)*(n-r) := by
        have en : n=l+(n-l) := by omega
        have em : n=r+(n-r) := by omega
        grind
      omega
  · have a:=Nat.mul_le_mul_left l hr
    have b:=Nat.mul_le_mul_right r hl
    rcases Nat.le_total l r with h|h
    · rw [Nat.min_eq_left h,Nat.mul_comm n];exact a
    · rw [Nat.min_eq_right h];exact b

def low (n l r : Nat) := density (l+r-n) n
def high (n l r : Nat) := density (min l r) n
def independent (n l r : Nat) := density (l*r) (n*n)

theorem monotone (n a b : Nat) (h : a≤b) : density a n≤density b n := by
  unfold density
  exact Nat.div_le_div_right (by omega)

theorem bounds (n l r x : Nat) (h : feasible n l r x) :
    low n l r ≤ density x n ∧ density x n ≤ high n l r :=
  ⟨monotone _ _ _ ((sharp _ _ _ _).mp h).1,monotone _ _ _ ((sharp _ _ _ _).mp h).2⟩

def action (l h : Int) := max l (min 0 h)
def cost (a x : Int) := a*a-2*a*x

theorem inside (l h : Int) (order : l≤h) :
    l≤action l h ∧ action l h≤h := by unfold action;omega

/-- Exact minimax excess risk versus no intervention. The adversary
    selects any centred density inside the interval. The comparison
    is before CABAC quantisation, and holds for either sign of slope. -/
theorem saddle (l h x b : Int) (lo : l≤x) (hi : x≤h) :
    let a:=action l h
    cost a x ≤ cost a a ∧ cost a a ≤ cost b a := by
  have g : 0≤action l h*(x-action l h) := by
    by_cases p : 0≤l
    · apply Int.mul_nonneg <;> unfold action <;> omega
    · by_cases z : h≤0
      · apply Int.mul_nonneg_of_nonpos_of_nonpos <;> unfold action <;> omega
      · rw [show action l h=0 by unfold action;omega]
        simp
  have s : 0≤(b-action l h)*(b-action l h) := by
    by_cases p : action l h≤b
    · exact Int.mul_nonneg (by omega) (by omega)
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  unfold cost
  grind

def predict (n l r : Nat) (c : Int) :=
  action ((low n l r:Int)-c) ((high n l r:Int)-c)

theorem legal (n l r : Nat) (hl : l≤n) (hr : r≤n) (hn : 0<n)
    (c : Int) (hc : 0≤c ∧ c≤1024) : -1024≤predict n l r c ∧ predict n l r c≤1024 := by
  have p:=range (min l r) n (by omega) hn
  have e:=range (l+r-n) n (by omega) hn
  unfold predict action high low
  omega

end TSPred.OverlapEnvelope
