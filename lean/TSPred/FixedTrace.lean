module
public import TSPred.NativePartition
@[expose] public section

namespace TSPred.FixedTrace
open NativePartition

/-- Only regular bins advance the native probability state. The actual
    arithmetic interval also depends on order and must be reconstructed. -/
structure Bin where
  id : Nat
  bit : Bool
  overrideQ15 : Option Nat

abbrev State := Nat → Model

def localStep (s : Model) (e : Bin) :=
  match e.overrideQ15 with
  | none => step s e.bit
  | some q => { step (setPartition s q) e.bit with weight := s.weight }

theorem local_exit (s : Model) (e : Bin) : localStep s e = step s e.bit := by
  unfold localStep
  split
  · rfl
  · apply exact_exit

def update (s : State) (e : Bin) : State :=
  fun key => if key=e.id then localStep (s key) e else s key

def selected (s : State) (e : Bin) :=
  match e.overrideQ15 with
  | some q => index (setPartition (s e.id) q)
  | none => index (s e.id)

def bits (key : Nat) (events : List Bin) :=
  (events.filter (fun e => e.id==key)).map Bin.bit

/-- The state at a single context at a CTU boundary depends only on that
    context's ordered subsequence, even with effective-state overrides. -/
theorem projection (key : Nat) (s : State) (events : List Bin) :
    (events.foldl update s) key = (bits key events).foldl step (s key) := by
  induction events generalizing s with
  | nil => rfl
  | cons e rest ih =>
    rw [List.foldl_cons,ih]
    by_cases h : e.id=key
    · simp [bits,update,h,local_exit]
    · simp [bits,update,h,Ne.symm h]

theorem equivalent_boundary (s : State) (xs ys : List Bin)
    (order : ∀ key, bits key xs = bits key ys) :
    xs.foldl update s = ys.foldl update s := by
  funext key
  rw [projection,projection,order key]

theorem swap (s : State) (x y : Bin) (disjoint : x.id≠y.id) :
    update (update s x) y = update (update s y) x ∧
    selected (update s x) y = selected s y ∧ selected (update s y) x = selected s x := by
  constructor
  · funext key
    simp only [update]
    split <;> split <;> grind
  · simp [selected,update,disjoint,Ne.symm disjoint]

/-- Stable postponement of all sign contexts in one CTU. Preservation
    holds without independence assumptions between sign and other bins.
    If the reconstruction walk changes order within one sign context,
    the equality cannot be inferred from this theorem. -/
def postpone (sign : Nat → Bool) (xs : List Bin) :=
  xs.filter (fun e => !sign e.id) ++ xs.filter (fun e => sign e.id)

theorem stable (s : State) (sign : Nat → Bool) (xs : List Bin) :
    (postpone sign xs).foldl update s = xs.foldl update s := by
  apply equivalent_boundary
  intro k
  have yes : (fun e : Bin => e.id == k && sign e.id) =
      (fun e : Bin => e.id == k && sign k) := by
    funext e
    by_cases h : e.id=k
    · simp [h]
    · simp [show (e.id==k)=false by simpa using h]
  have no : (fun e : Bin => e.id == k && !sign e.id) =
      (fun e : Bin => e.id == k && !sign k) := by
    funext e
    by_cases h : e.id=k
    · simp [h]
    · simp [show (e.id==k)=false by simpa using h]
  simp only [bits,postpone,List.filter_append,List.filter_filter,yes,no]
  cases h : sign k <;> simp

end TSPred.FixedTrace
