module
public import TSPred.DependentSupport
@[expose] public section
namespace TSPred.TerminalSign
open TSPred.DependentSupport

def decodeState (mode : Fin 3) (highToLow : List Nat) :=
  highToLow.foldl (fun s a=>transition (table mode) s (a%2)) 0
def bit (mode st : Nat) := (st / (if mode=2 then 2 else 1))%2

theorem toggle4 (s : Fin 4) : bit 1 (transition (table 1) s 0) + bit 1 (transition (table 1) s 1)=1 := by decide +revert
theorem toggle8 (s : Fin 8) : bit 2 (transition (table 2) s 0) + bit 2 (transition (table 2) s 1)=1 := by decide +revert

def zeros (packed n s : Nat) := (List.replicate n (0:Nat)).foldl (fun st b => transition packed st b) s
theorem skipped_group4 (s : Fin 4) : zeros (table 1) 16 s=s.val := by decide +revert
theorem skipped_group8 (s : Fin 8) : zeros (table 2) 16 s=s.val := by decide +revert

theorem final_step (mode : Fin 3) (ac : List Nat) (dc : Nat) :
    decodeState mode (ac++[dc])=transition (table mode) (decodeState mode ac) (dc%2) := by simp [decodeState]

/-- Ties use the native reverse scan within each equal-magnitude group. DC is
    scan 0, hence last in every equal-magnitude tie. -/
def dcRank (dc : Nat) (other : List Nat) := (other.filter (fun a=>a≥dc)).length

structure Candidate where
  id : Int
  j : Int
  hide : Bool
  stateBit : Nat
deriving Repr,Inhabited,DecidableEq

def feasible (sign : Nat) (c : Candidate) := !c.hide || c.stateBit==sign
def cost (c : Candidate) := c.j-(if c.hide then 32768 else 0)
def silent : Candidate := ⟨-1,0,false,0⟩
def pick (sign : Nat) (a c : Candidate) := if feasible sign c && cost c < cost a then c else a
def best (sign : Nat) (cs : List Candidate) := cs.foldl (pick sign) silent

theorem dominance (sg : Nat) (cs : List Candidate) (a : Candidate) (ok : feasible sg a=true) :
    feasible sg (cs.foldl (pick sg) a)=true ∧ cost (cs.foldl (pick sg) a)≤cost a ∧
      ∀ c∈cs, feasible sg c=true → cost (cs.foldl (pick sg) a)≤cost c := by
  induction cs generalizing a with
  | nil=>simp [ok]
  | cons c cs ih=>
    let p:=pick sg a c
    have legal : feasible sg p=true := by dsimp [p,pick];split <;> simp_all <;> omega
    have lower : cost p≤cost a := by dsimp [p,pick];split <;> simp_all <;> omega
    have alt : feasible sg c=true → cost p≤cost c := by dsimp [p,pick];split <;> simp_all <;> omega
    have h:=ih p legal
    change feasible sg (List.foldl (pick sg) p cs)=true ∧ cost (List.foldl (pick sg) p cs)≤cost a ∧ _
    exact ⟨h.1,Int.le_trans h.2.1 lower,fun x m hx=>by
      rcases List.mem_cons.mp m with rfl|m;exact Int.le_trans h.2.1 (alt hx);exact h.2.2 _ m hx⟩

theorem best_feasible (sg : Nat) (cs : List Candidate) :
    feasible sg (best sg cs)=true ∧ cost (best sg cs)≤0 ∧
    ∀ c∈cs, feasible sg c=true → cost (best sg cs)≤cost c := dominance sg cs silent (by rfl)

theorem one_bit_cap (anchor : Int) (c : Candidate) (lower : anchor≤c.j) :
    anchor-32768≤cost c := by unfold cost;split <;> omega

theorem aligned (anchor : Candidate) (h : anchor.hide=true) : cost anchor=anchor.j-32768 := by simp [cost,h]

end TSPred.TerminalSign
