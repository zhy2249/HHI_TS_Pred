module
public import TSPred.TerminalSign
@[expose] public section
namespace TSPred.SoftSyndrome
open TSPred.TerminalSign

def rate (z o : Int) (sg : Nat) (c : Candidate) :=
  if c.hide then (if c.stateBit==sg then z else o)-32768 else 0
def adjusted (z o : Int) (sg : Nat) (c : Candidate) := c.j+rate z o sg c

/-- The anchor path itself remains representable for every positive-probability
    row. Every native grid charge is in [0,10*32768]. A price gap at or beyond
    12 bits cannot change this optimum, so it may be compressed in a receipt. -/
theorem clipped_unreachable (a c : Candidate) (z o : Int) (sg : Nat)
    (prices : 0≤z ∧ z≤327680 ∧ 0≤o ∧ o≤327680) (far : a.j+393216≤c.j) :
    adjusted z o sg a<adjusted z o sg c := by
  unfold adjusted rate
  repeat' split
  all_goals omega

def low (a : Int) (xs : List Int) := xs.foldl min a
theorem lower (a : Int) (xs : List Int) : low a xs≤a ∧ ∀ v∈xs, low a xs≤v := by
  induction xs generalizing a with
  | nil=>simp [low]
  | cons b xs ih=>
    have h:=ih (min a b)
    change low (min a b) xs≤a ∧ ∀ v∈b::xs,low (min a b) xs≤v
    exact ⟨by omega,fun v hv=>by rcases List.mem_cons.mp hv with rfl|hv;omega;exact h.2 _ hv⟩

/-- z,o are literal entries from the codec table; all-zero is a separate
    survivor. The original absolute objective is measured relative to it. -/
def terminal (z o : Int) (sg : Nat) (v : List Candidate) := low 0 (v.map (adjusted z o sg))
theorem local_bound (z o : Int) (sg : Nat) (v : List Candidate) (c : Candidate) (member : c∈v) :
    terminal z o sg v≤adjusted z o sg c :=
  (lower _ _).2 _ (List.mem_map.mpr ⟨c,member,rfl⟩)

def ensemble (price : α→β→Int) (inputs : List α) (j : β) := (inputs.map (fun a=>price a j)).sum
/-- One row is shared by all blocks of its decoder-visible class. -/
theorem shared_row_bound (price : α→β→Int) (inputs : List α) (start : β) (js : List β)
    (j : β) (mem : j∈js) :
    low (ensemble price inputs start) (js.map (ensemble price inputs)) ≤ ensemble price inputs j :=
  (lower _ _).2 _ (List.mem_map.mpr ⟨j,mem,rfl⟩)

theorem syndrome_inverse (sign parity : Bool) : xor (xor sign parity) parity=sign := by cases sign <;> cases parity <;> rfl
end TSPred.SoftSyndrome
