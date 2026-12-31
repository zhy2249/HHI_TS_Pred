import Std

namespace TQ11
-- The ternary head of each ordinal amplitude and its unaffected tail.
def digit (m : Nat) := min 2 m
def spill (m : Nat) := m - 2
def nzc (m : Nat) := if m=0 then 0 else 1
def exc (m : Nat) := if m≤1 then 0 else 1

theorem layers (m : Nat) : digit m = nzc m + exc m := by
  unfold digit nzc exc;grind
theorem recover_digit (m : Nat) : digit m + spill m=m := by
  unfold digit spill; omega
theorem nesting (m : Nat) : exc m ≤ nzc m := by unfold exc nzc;grind
theorem spill_gate (m : Nat) : m≥2 ↔ digit m=2 := by unfold digit;omega
theorem parity (m : Nat) : (digit m+spill m)%2=m%2 := by rw [recover_digit]

def clipped (v : Nat) := min 8 v
def side (v : Nat) := (v-8)%2
def rice (v : Nat) := (v-8)/2
theorem full (v : Nat) : clipped v + side v + 2*rice v=v := by
  unfold clipped side rice;omega
theorem truncated (v : Nat) : digit (clipped v)=digit v := by unfold clipped digit;omega
theorem high_layer (v : Nat) : spill (clipped v)=min (v-2) 6 := by unfold spill clipped;omega
theorem even_tail (v : Nat) : (clipped v + side v)%2=v%2 := by
  unfold side clipped;omega

-- A regular two-slot word stops immediately on a high leading mark.
def token (a b : Nat) : Nat := if a<2 then 3*a+digit b else 6
def first (r : Nat) := if r=6 then 2 else r/3
def second (r : Nat) := if r=6 then none else some (r%3)
theorem seven (a b : Nat) : token a b<7 := by
  unfold token digit;split <;> omega
theorem lead (a b : Nat) : first (token a b)=digit a := by
  unfold first token digit;split <;> split <;> omega
theorem follower (a b : Nat) (h : a<2) :
    second (token a b)=some (digit b) := by
  unfold second token digit
  rw [ite_eq_left h];split
  · omega
  · congr 1;omega
theorem single (a b : Nat) : token a b=6 ↔ a≥2 := by
  unfold token digit;split <;> omega
theorem escaped (a b : Nat) (h : a≥2) : second (token a b)=none := by
  rw [(single a b).mpr h];rfl
theorem rank_exists (r : Nat) (h : r<6) : token (r/3) (r%3)=r := by
  unfold token digit;split <;> omega
theorem rank_boundary : token 2 0 = 6 := rfl
theorem tail_complete (a b : Nat) : first (token a b) + spill a=a := by
  rw [lead,recover_digit]
theorem second_complete (a b : Nat) (h : a<2) :
   (token a b)%3 + spill b=b := by unfold token digit spill;rw [ite_eq_left h];omega
theorem pair_equality (a b x y : Nat) (h : a<2) (e : token a b=token x y)
    (t : spill b=spill y) : a=x ∧ b=y := by
  have m : x<2 := by
    by_cases hx : x<2
    · exact hx
    · have := (single x y).mpr (by omega)
      have := (single a b).mp (by omega)
      omega
  have s := second_complete a b h
  have u := second_complete x y m
  have f := lead a b
  rw [e,lead] at f;unfold digit at f;omega

def consume (m : Nat) := 1+min m 7
theorem schedule (a r : Nat) (hr : r≥10) (h : a<2) :
    8 ≤ r - consume a := by unfold consume;omega
theorem sharp : (9:Nat) - consume 1 < 8 := by decide
theorem unchanged (a b r : Nat) :
    r - consume a - consume b = r - (consume a + consume b) := by omega
theorem head_work (a : Nat) : 1 + nzc a + min 6 (a-1) = consume a := by
  unfold nzc consume;split <;> omega
theorem group_tail (j : Nat) (h : j≥3) : j-1>1 := by omega

def count (p : Nat → Nat) (v : List Nat) := (v.map p).sum
theorem group_mass (v : List Nat) :
    count digit v=count nzc v+count exc v := by
  unfold count;induction v with
  | nil => rfl
  | cons a l ih => simp only [List.map_cons,List.sum_cons,layers];omega
theorem group_limits (v : List Nat) :
    count exc v ≤ count nzc v ∧ count nzc v ≤ v.length := by
  unfold count;induction v with
  | nil => simp
  | cons a l ih =>
    have := nesting a
    have h : nzc a ≤ 1 := by unfold nzc;split <;> omega
    simp only [List.map_cons,List.sum_cons,List.length_cons];omega
end TQ11
#print axioms TQ11.layers
#print axioms TQ11.recover_digit
#print axioms TQ11.nesting
#print axioms TQ11.spill_gate
#print axioms TQ11.parity
#print axioms TQ11.full
#print axioms TQ11.truncated
#print axioms TQ11.high_layer
#print axioms TQ11.even_tail
#print axioms TQ11.seven
#print axioms TQ11.lead
#print axioms TQ11.follower
#print axioms TQ11.single
#print axioms TQ11.escaped
#print axioms TQ11.rank_exists
#print axioms TQ11.rank_boundary
#print axioms TQ11.tail_complete
#print axioms TQ11.second_complete
#print axioms TQ11.pair_equality
#print axioms TQ11.schedule
#print axioms TQ11.sharp
#print axioms TQ11.unchanged
#print axioms TQ11.head_work
#print axioms TQ11.group_tail
#print axioms TQ11.group_mass
#print axioms TQ11.group_limits
