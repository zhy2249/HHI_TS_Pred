module
public import TSPred.HistoryProjection
@[expose] public section
namespace TSPred.StableMass
open HistoryProjection

/-- Given the two already frozen changed-support rows, the new stable branch
    is the only free integer. All rows share the same midpoint offset. -/
def target (m : Mass) (l j h : Int) : Int :=
  (weight m:Int)*j-(m.less:Int)*l-(m.more:Int)*h
def imbalance (m : Mass) (l j h s : Int) := (m.equal:Int)*s-target m l j h
def objective (m : Mass) (l j h s : Int) := (imbalance m l j h s).natAbs

theorem mean_midpoint (m : Mass) (l j h s : Int) :
    (m.less:Int)*(2*l+1)+(m.equal:Int)*(2*s+1)+(m.more:Int)*(2*h+1)-
    (weight m:Int)*(2*j+1)=2*imbalance m l j h s := by
  simp only [imbalance,target,weight,Int.natCast_add]
  grind

def rows := (List.range 512).map Int.ofNat
def stable (m : Mass) (l j h : Int) := TemporalRank.choose (objective m l j h) j rows

theorem minimum (m : Mass) (l j h : Int) {r : Nat} (allowed : r<512) :
    objective m l j h (stable m l j h) ≤ objective m l j h r := by
  apply (TemporalRank.choose_minimizes (objective m l j h) j rows).2
  exact List.mem_map.mpr ⟨r,List.mem_range.mpr allowed,rfl⟩

theorem never_worsens_mean_error (m : Mass) (l j h : Int) :
    objective m l j h (stable m l j h) ≤ objective m l j h j :=
  (TemporalRank.choose_minimizes _ j rows).1

theorem exact_if_attainable (m : Mass) (l j h : Int) {r : Nat} (legal : r<512)
    (reachable : (m.equal:Int)*(r:Int)=target m l j h) :
    imbalance m l j h (stable m l j h)=0 := by
  have le:=minimum m l j h legal
  simp [objective,imbalance,reachable] at le
  simpa [imbalance] using le

/-- The changed branch and the stable branch are disjoint in the actual
    bit sequence, so their integer fractional contributions add exactly. -/
theorem disjoint_price (changed : Bool) (base old newStable : Int) :
    (if changed then old else newStable)-base =
    ((if changed then old else base)-base)+((if changed then base else newStable)-base) := by
  cases changed <;> simp
end TSPred.StableMass
