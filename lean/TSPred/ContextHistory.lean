module
public import TSPred.NativePartition
@[expose] public section
namespace TSPred.ContextHistory

abbrev Event := Nat×Bool
def applyOne (update : α→Bool→α) (states : Nat→α) (v : Event) : Nat→α :=
  fun i=>if i=v.1 then update (states i) v.2 else states i
def bins (i : Nat) : List Event→List Bool
  | []=>[]
  | e::es=>if i=e.1 then e.2::bins i es else bins i es

theorem only_own_bins (update : α→Bool→α) (states : Nat→α) (events : List Event) (i : Nat) :
    (events.foldl (applyOne update) states) i=(bins i events).foldl update (states i) := by
  induction events generalizing states with
  | nil=>rfl
  | cons e es ih=>
    simp only [List.foldl_cons,ih,bins]
    by_cases same : i=e.1 <;> simp [same,applyOne]

theorem reordering (update : α→Bool→α) (s : Nat→α) (a b : List Event)
    (same : ∀ i, bins i a=bins i b) :
    a.foldl (applyOne update) s=b.foldl (applyOne update) s := by
  funext i;rw [only_own_bins,only_own_bins,same]

/-- The actual two effective states and two stored states remain native
    after one event, including when bins from other physical contexts move. -/
theorem modified_step (s : NativePartition.Model) (p : Nat) (b : Bool) :
  {NativePartition.step (NativePartition.setPartition s p) b with weight:=s.weight}=NativePartition.step s b :=
  NativePartition.exact_exit ..

def absLoss (a b : Int) := (a-b).natAbs
theorem fits_cached_sample (a b : Int) (aok : -32768≤a ∧ a≤32767) (bok : -32768≤b ∧ b≤32767) :
    absLoss a b≤65535 := by unfold absLoss;omega

theorem packed_total (losses : List Nat) (n : Nat) (word : n<256) (len : losses.length≤128)
    (bound : ∀ x∈losses, x≤65535) : losses.sum*256+n<2^32 := by
  have sum_le (xs : List Nat) (h : ∀ x∈xs, x≤65535) : xs.sum≤xs.length*65535 := by
    induction xs with
    | nil=>simp
    | cons x xs ih=>
      have head:=h x (by simp)
      have tail:=ih (fun y hy=>h y (List.mem_cons_of_mem _ hy))
      simp;omega
  have size:=sum_le losses bound
  omega

end TSPred.ContextHistory
