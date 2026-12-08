module
public import TSPred.CF2Price
public import TSPred.SuffixCut

@[expose] public section
namespace TSPred.R16.SuffixPrice
open CF2Price CertifiedCF2 QuantBudget

/-- Positions includes the current coefficient. Native estimated may be negative. -/
def eligible (estimated : Int) (p : Prefix) (positions : Nat) (seen : Bool) : Bool :=
  estimated ≥ 8 && SuffixCut.forcedTwo p positions seen

/-- The existing sequential counter charges the new winner as if it were priced
    by the original second-pass estimator, retaining its significance-bin convention. -/
def fullDebit (s : CF2Price.Site) (w : Trial) : Nat :=
  w.bins + min 4 (encodeLevel s.predictor w.level / 2)

def corrected (s : CF2Price.Site) : Trial × Nat :=
  let w := winner s true none
  (w, fullDebit s w)

private theorem initial_charge (s : CF2Price.Site) (r : Nat) :
    let z := initial s true r
    z.bins = (rate s true z.level none).2 + (if s.last then 0 else 1) := by
  cases h : s.last <;> by_cases small : r < 3 <;> simp [initial,h,small,rate,encodeLevel]

theorem winner_charge (s : CF2Price.Site) :
    let w := winner s true none
    w.bins = (rate s true w.level none).2 + (if s.last then 0 else 1) := by
  have offered := winner_is_offered s true none
  rcases List.mem_cons.mp offered with h | h
  · rw [h]
    exact initial_charge s _
  · simp only [options] at h
    split at h
    · simp at h
    · obtain ⟨a,_,ha⟩ := List.mem_map.mp h
      rw [← ha]
      cases hlast : s.last <;> simp [trial,hlast]

theorem charged_as_original (s : CF2Price.Site) (gt : GreaterFour) :
    (corrected s).2 = (rate s true (corrected s).1.level (some gt)).2 +
                      (if s.last then 0 else 1) := by
  simp only [corrected,fullDebit,full_bins,winner_charge]
  omega

theorem actual_cf2 (estimated : Int) (pre : List Nat) (a : Nat) (tail : List Nat) (b : Nat)
    (on : eligible estimated (prefixState ⟨b,0⟩ pre) (tail.length+1) (SuffixCut.seen pre) = true)
    (sig : (pre ++ a::tail).all (· == 0) = false) :
    (groupPlan (pre ++ a::tail) b).1[pre.length]? = some (2 : Int) := by
  simp only [eligible,Bool.and_eq_true] at on
  exact SuffixCut.certified pre a tail b on.2 sig

theorem threshold_fits (ms : List Nat) (b k : Nat) (seen : Bool) (prior : ms.length ≤ 1024)
    (remaining : k ≤ 1024) :
    (groupState ⟨b,0⟩ false ms).greater + 4 + SuffixCut.minimum k seen < 2^31 := by
  have bound := (group_bounds ms ⟨b,0⟩ false).2
  simp only [Nat.zero_add] at bound
  cases seen <;> simp [SuffixCut.minimum] <;> omega

end TSPred.R16.SuffixPrice
