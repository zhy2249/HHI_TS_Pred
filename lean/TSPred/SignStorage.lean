module
public import TSPred.ReducedSignCost
@[expose] public section
namespace TSPred.SignStorage

/-- Flags 2 and 3 are reserved by the experimental terminal-sign reader;
    the stored encoder correction uses bit zero and leaves bit one free. -/
def pack (correction : Bool) (cls : Nat) := 4*cls+(if correction then 1 else 0)
def flag (word : Nat) := word%2
def group (word : Nat) := word/4

theorem unpack (b : Bool) (c : Nat) :
    flag (pack b c)=(if b then 1 else 0) ∧ group (pack b c)=c := by
  cases b <;> simp only [pack,flag,group,Bool.false_eq_true,ite_false,ite_true] <;> constructor <;> omega

theorem byte (b : Bool) (c : Nat) (ok : c<16) : pack b c<64 := by
  cases b <;> simp [pack] <;> omega

def live (area countWord : Nat) := min area (countWord%65536)
def copy (n : Nat) (src dst : Nat→Nat) (i : Nat) := if i<n then src i else dst i

theorem live_unchanged (source target : Nat→Nat) (area count i : Nat) (atSite : i<live area count) :
    copy (live area count) source target i=copy area source target i := by
  have inRange : i<area := Nat.lt_of_lt_of_le atSite (Nat.min_le_left _ _)
  simp [copy,atSite,inRange]

theorem live_source (s d : Nat→Nat) (n i : Nat) (bound : i<n) : copy n s d i=s i := by simp [copy,bound]

/-- On expanding a prefix, newly live slots are initialized by the producer.
    Any earlier difference in the unobserved tail then disappears. -/
theorem grow (a b new : Nat→Nat) (old next : Nat) (same : ∀ i<old, a i=b i) :
    ∀ i<next, (if i<old then a i else new i)=(if i<old then b i else new i) := by
  intro i _; split <;> simp_all

end TSPred.SignStorage
