module
public import TSPred.TSSelection
public import TSPred.PhaseForecast
@[expose] public section
namespace TSPred.SilentExposure

/-- Keep R85's two distances distinct. At distance one the earlier
    endpoint is already present in R82. Equal distance alone does not
    imply silence. Inputs are reference occupancies, never target hits. -/
def family (dl dr : Nat) (l r : Int) :=
  if dl>0 ∧ dl=dr ∧ l=0 ∧ r=0 then if dl=1 then 1 else 2 else 0

def cell (sites : Nat) := 10-Nat.log2 sites

theorem exchangeable (dl dr : Nat) (l r : Int) :
    family dl dr l r=family dr dl r l := by unfold family;grind

theorem logOrder (a b : Nat) (order : a≤b) : Nat.log2 a≤Nat.log2 b := by
  rw [Nat.log2_def a, Nat.log2_def b]
  by_cases small : 2≤a
  · have := logOrder (a/2) (b/2) (by omega)
    simp [small,show 2≤b by omega,this]
  · simp [small]
termination_by b
decreasing_by omega

theorem grid (a b : Nat) (order : a≤b) : cell b≤cell a := by
  unfold cell
  have := logOrder _ _ order
  omega

/-- a,b are conditional skip/non-skip masses at the previous nested
    footprint with the same native features. u,v are survival factors
    for keeping the extended footprint empty, in the same units. -/
def extend (a b u v : Nat) := (a*u,b*v)

theorem addedEvidence (a b u v : Nat) (h : v≤u) :
    a * (extend a b u v).2 ≤ b * (extend a b u v).1 := by
  have le:=Nat.mul_le_mul_left (a*b) h
  simp only [extend]
  grind

theorem repeated (a b : Nat) (xs : List (Nat × Nat)) (h : ∀ z∈xs,z.2≤z.1) :
    a * (xs.foldl (fun s z=>extend s.1 s.2 z.1 z.2) (a,b)).2 ≤
    b * (xs.foldl (fun s z=>extend s.1 s.2 z.1 z.2) (a,b)).1 := by
  have general (s : Nat × Nat) (ys : List (Nat × Nat))
      (ord : ∀ z∈ys,z.2≤z.1) (start : a*s.2≤b*s.1) :
      a * (ys.foldl (fun p z=>extend p.1 p.2 z.1 z.2) s).2 ≤
      b * (ys.foldl (fun p z=>extend p.1 p.2 z.1 z.2) s).1 := by
    induction ys generalizing s with
    | nil => exact start
    | cons x ys ih =>
      rw [List.foldl_cons]
      apply ih _ (fun z hz=>ord z (by simp [hz]))
      have t:=Nat.mul_le_mul start (ord x (by simp))
      simp only [extend]
      grind
  exact general _ _ h (by simp [Nat.mul_comm])

/-- Hidden block types can break the conditional requirement. A skip
    population with silence rate 3/4 and non-skip mixture half certain
    silence and half certain activity. After one site skip is favoured,
    whereas after three sites it is disfavoured. -/
theorem hidden : 2*3>4 ∧ 2*3^3<4^3 := by decide

/-- Skip⇒zero support is checked separately on every coded bin. Among
    its exceptions distinguish new support from silent non-skip. -/
def base (u v : Int) := v-u
def surcharge (z o a b : Int) := (a-z)-(b-o)
def pay (z o a b : Int) (skip : Bool) := if skip then b-o else a-z
theorem split (z o a b : Int) (skip active : Bool)
    (observed : skip=true → active=false) :
    pay z o a b skip = base o b +
      (if active then surcharge z o a b else 0) +
      (if !active && !skip then surcharge z o a b else 0) := by
  unfold pay base surcharge
  cases skip <;> cases active <;> simp_all <;> omega

theorem drift (n m x y : Int) (zero : n=0 → x=0) (zero' : m=0 → y=0) :
    PhaseForecast.coverage n m x y + PhaseForecast.response n m x y = (x:Rat)-y :=
  PhaseForecast.split n m x y zero zero'

/-- Training order pertains to the residual odds, a stronger hypothesis
    than increasing absolute skip probability after observing silence. -/
theorem residualReversal :
    let actualSmall:=3
    let actualLarge:=4
    let nativeSmall:=2
    let nativeLarge:=5
    actualLarge>actualSmall ∧ actualLarge*nativeSmall<actualSmall*nativeLarge := by decide

end TSPred.SilentExposure
