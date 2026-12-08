module
public import TSPred.SuffixCut
public import TSPred.CF2Price

@[expose] public section
namespace TSPred.R16.RankCut
open QuantBudget CertifiedCF2 SuffixCut CF2Price

/-- Number of first-pass bins with an offered rank of at least two and the
    least costly remaining suffix. The current position is additional to n. -/
def minimumLarge (n : Nat) (alreadyNonzero : Bool) :=
  (if alreadyNonzero || n != 0 then 4 else 3) + n

def priceTwo (p : Prefix) (n : Nat) (alreadyNonzero : Bool) : Bool :=
  decide (4 ≤ p.firstLeft ∧ p.firstLeft < p.greater + 4 + minimumLarge n alreadyNonzero)

private theorem first_large (a : Nat) (tail : List Nat) (old : Bool) (big : 2 ≤ a) :
    first (a::tail) old =
    (if old || tail.length != 0 then 4 else 3) + first tail true := by
  have nz : a ≠ 0 := by omega
  have bn : (a != 0) = true := bne_iff_ne.mpr nz
  cases tail <;> cases old <;> simp [first,passOneBins,nz,bn,show 1 < a by omega]

theorem lower_bound (a : Nat) (tail : List Nat) (old : Bool) (big : 2 ≤ a) :
    minimumLarge tail.length old ≤ first (a::tail) old := by
  rw [first_large a tail old big]
  exact Nat.add_le_add_left (first_seen tail) _

theorem attained (n : Nat) (old : Bool) :
    first (2 :: List.replicate n 0) old = minimumLarge n old := by
  rw [first_large 2 _ old (by decide),first_zeros]
  simp [minimumLarge]

theorem big_cut (pre : List Nat) (a : Nat) (tail : List Nat) (b : Nat)
    (on : priceTwo (prefixState ⟨b,0⟩ pre) tail.length (seen pre) = true)
    (big : 2 ≤ a) :
    (groupPlan (pre ++ a::tail) b).1[pre.length]? = some (2 : Int) := by
  simp only [priceTwo,decide_eq_true_eq] at on
  have sig : (pre ++ a::tail).all (· == 0) = false := by simp [show a ≠ 0 by omega]
  rw [actual_cut pre a tail b on.1 sig]
  have bound := lower_bound a tail (seen pre) big
  split <;> (first | rfl | omega)

theorem large_iff (pre : List Nat) (n b : Nat) (active : 4 ≤ (prefixState ⟨b,0⟩ pre).firstLeft) :
    priceTwo (prefixState ⟨b,0⟩ pre) n (seen pre) = true ↔
    ∀ a tail, 2 ≤ a → tail.length = n →
      (groupPlan (pre ++ a::tail) b).1[pre.length]? = some (2 : Int) := by
  constructor
  · intro on a tail big ht
    exact big_cut pre a tail b (ht ▸ on) big
  · intro all
    have h := all 2 (List.replicate n 0) (by decide) (by simp)
    rw [actual_cut pre 2 _ b active (by simp),attained] at h
    simp only [priceTwo,decide_eq_true_eq]
    refine ⟨active,?_⟩
    split at h <;> (first | contradiction | omega)

/-- For a significant group this selects the scored greater-than table using
    the normative pass endpoint of the completion. A zero group emits no symbol. -/
def completedTable (pre : List Nat) (b m : Nat) (tail : List Nat) (t : GreaterFour) :=
  if (groupPlan (pre ++ m::tail) b).1[pre.length]? == some (10 : Int) then some t else none

/-- Both Q15 returns (including charged bins) coincide even for a small rank
    whose actual completed group still uses the second pass. -/
theorem same_rate (pre : List Nat) (b : Nat) (s : CF2Price.Site) (a : Nat) (tail : List Nat) (t : GreaterFour)
    (on : priceTwo (prefixState ⟨b,0⟩ pre) tail.length (seen pre) = true) :
    rate s true a (completedTable pre b (encodeLevel s.predictor a) tail t) = rate s true a none := by
  by_cases small : encodeLevel s.predictor a ≤ 1
  · unfold completedTable
    split
    · exact small_rank_price s a t small
    · rfl
  · have cut := big_cut pre (encodeLevel s.predictor a) tail b on (by omega)
    simp [completedTable,cut]

/-- Each offered q may have a different later coefficient suffix. Preserve C++
    ordering, zero early return, significance cost, binary64 operations and ties. -/
theorem same_winner (pre : List Nat) (b n : Nat) (s : CF2Price.Site) (tails : Nat → List Nat) (t : GreaterFour)
    (layout : ∀ a, (tails a).length = n)
    (on : priceTwo (prefixState ⟨b,0⟩ pre) n (seen pre) = true) :
    let qs := levels s
    let start := initial s true (qs.headD 0)
    let offered := if !s.last && qs.headD 0 == 0 then [] else
      qs.map (fun a => trial s true a (completedTable pre b (encodeLevel s.predictor a) (tails a) t))
    offered.foldl keepBest start = winner s true none := by
  have eq : (fun a => trial s true a (completedTable pre b (encodeLevel s.predictor a) (tails a) t)) =
            (fun a => trial s true a none) := by
    funext a
    simp only [trial,same_rate pre b s a (tails a) t (by simpa [layout] using on)]
  simp only [eq,winner,options]

theorem threshold_fits (ms : List Nat) (b n : Nat) (old : Bool) (prior : ms.length ≤ 1024) (remaining : n ≤ 1024) :
    (groupState ⟨b,0⟩ false ms).greater + 4 + minimumLarge n old < 2^31 := by
  have bound := (group_bounds ms ⟨b,0⟩ false).2
  simp only [Nat.zero_add] at bound
  unfold minimumLarge
  split <;> omega

end TSPred.R16.RankCut
