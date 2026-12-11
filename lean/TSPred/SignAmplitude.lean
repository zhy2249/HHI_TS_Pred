module
public import TSPred.SupportExtent
@[expose] public section
namespace TSPred.SignAmplitude

/-- A scalar boundary direction after subtracting reconstructed coefficients
    whose signs have already been fixed. The remaining terms and modelling
    error can oppose the target sign. -/
theorem robust_positive (a rest noise e : Int) (margin : rest+noise<a) (err : -(rest+noise)≤e) :
    0<a+e := by omega
theorem robust_negative (a rest noise e : Int) (margin : rest+noise<a) (err : e≤rest+noise) :
    -a+e<0 := by omega

def band (a : Nat) := min 4 a.log2
def rival (a rest : Nat) := if rest=0 then 0 else if a>rest then 1 else if a=rest then 2 else 3
def basis (x y : Nat) := (if x=0 then 1 else 0)+2*(if y=0 then 1 else 0)
def cell (a rest x y : Nat) := basis x y + 4*(rival a rest+4*band a)
theorem bound (a rest x y : Nat) : cell a rest x y<80 := by
  have b : band a≤4 := Nat.min_le_left _ _
  have h : rival a rest≤3 := by unfold rival;grind
  have pos : basis x y≤3 := by unfold basis;grind
  unfold cell;omega

/-- Ties in amplitude use the native reverse scan. Prepare an independently
    executable list before restricting to the SPS' maximum count. -/
structure Entry where
  amp : Nat
  x : Nat
  y : Nat
  scan : Nat
deriving Repr,BEq,Inhabited

def precedes (a b : Entry) : Bool := a.amp>b.amp || (a.amp==b.amp && a.scan>b.scan)
def chosen (items : List Entry) (limit : Nat) := ((items.filter fun e=>e.amp != 0).mergeSort precedes).take limit

theorem limit (xs : List Entry) (n : Nat) : (chosen xs n).length≤n := by
  simp only [chosen,List.length_take];exact Nat.min_le_left _ _
theorem contained (xs : List Entry) (n : Nat) {e : Entry} (h : e ∈ chosen xs n) : e ∈ xs := by
  unfold chosen at h
  have sorted := List.mem_of_mem_take h
  have filtered := (List.mergeSort_perm _ _).mem_iff.mp sorted
  exact (List.mem_filter.mp filtered).1

def state (xs : List Entry) : List Nat :=
  match xs with
  | []=>[]
  | a::tail => cell a.amp ((tail.map Entry.amp).sum) a.x a.y :: state tail

theorem complete (xs : List Entry) : (state xs).length=xs.length := by
  induction xs with
  | nil=>rfl
  | cons _ _ ih=>simp [state,ih]

end TSPred.SignAmplitude
