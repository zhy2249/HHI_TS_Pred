module
public import TSPred.OddsCenter
public import TSPred.NativePartition

/-! Late two-site nonempty support in ordinary residual coding. The native
    reverse scan descends from low+1 to low. Models see the zero DQ transition,
    including its possible CABAC slot alias, before pricing the virtual end. -/
@[expose] public section
namespace TSPred.DependentSupport
open TSPred.NonemptySupport TSPred.NativePartition

def table : Fin 3 → Nat
  | 0 => 0
  | 1 => 587280912
  | 2 => 6274468666787591456

def transition (packed state parity : Nat) := packed / 2^(8*state+4*(parity%2)) % 16

theorem native_state_range (mode : Fin 3) (s : Fin 8) (b : Bool) :
    transition (table mode) s.val (if b then 1 else 0) < 8 := by decide +revert

def clipMagnitude (a : Nat) := min (8+a%2) a

def offset (luma : Bool) (diag sum : Nat) :=
  min ((sum+1)/2) 5 + (if diag<2 then 6 else 0) + (if luma && decide (diag<5) then 6 else 0)

def ctxId (bases : Fin 4 → Nat) (state : Nat) (luma : Bool) (diag : Nat) (sample : List Nat) :=
  bases ⟨state%4, Nat.mod_lt _ (by decide)⟩ + offset luma diag ((sample.map clipMagnitude).sum)

theorem last_still_regular (before : Nat) :
    8 ≤ before-1 ↔ 9 ≤ before := by omega

def lastModel (current last : Nat) (ctx : Nat → Model) :=
  if last=current then step (ctx current) false else ctx last

/-- Current's hypothetical zero mutates only its own slot. Reading the next
    derived index after that update gives exactly the priced virtual model. -/
theorem virtual_slot (ctx : Nat → Model) (current last : Nat) :
    (fun id => if id=current then step (ctx id) false else ctx id) last = lastModel current last ctx := by
  by_cases eq : last=current <;> simp [lastModel,eq]

def proposed (mode native terminal : Nat) :=
  let p := representative (native/64)
  let alpha := representative (terminal/64)
  let t := if mode=1 then alpha else TSPred.OddsCenter.center scale alpha
  let e := exclude scale [p] t
  let q := adjusted scale p e
  if q/64=native/64 then native else q

theorem support_patterns (x y : Bool) (nonempty : x || y = true) :
    (if x then some y else none) = none → y = true := by
  cases x <;> cases y <;> simp_all

end TSPred.DependentSupport
