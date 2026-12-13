module
public import TSPred.EdgeEvidence
@[expose] public section
namespace TSPred.ComplementOdds
open BracketOdds

/-- Discordant masses in units of 1/1024 before adding half counts. -/
def up (j wins : Int) := (1023-2*j)*wins
def down (j misses : Int) := (2*j+1)*misses

theorem residual (j z o : Int) :
    up j o-down j z=1024*o-(2*j+1)*(z+o) := by
  unfold up down
  grind

/-- Calibration imposed on a mixture of disjoint populations need not
    hold on either. If global error is smaller than the deficit on the
    prefix set, the complementary population is overpredicted. -/
theorem opposite (a b u v bound : Int)
    (mixture : (a+u)-(b+v)≤bound) (deficit : bound<a-b) : u<v := by omega

/-- One-sided calibration. Preserve R89 when the measured correction
    on the full complement would increase the odds. -/
def fit (m : Mass) : Mass := ⟨min m.up m.down,m.down⟩

theorem cannot_raise (m : Mass) (j : Nat) (legal : j<512) (pos : 0<m.down) :
    tilt (fit m) j ≤ j := by
  have h : yes (fit m) j ≤ m.down*(2*j+1) :=
    Nat.mul_le_mul_right _ (Nat.min_le_right m.up m.down)
  have p : 0 < no (fit m) j := Nat.mul_pos pos (by omega)
  have zero : no (fit m) j = m.down*(1023-2*j) := rfl
  have s : 0 < total (fit m) j := by unfold total; omega
  unfold tilt
  have t : (511-j)*yes (fit m) j ≤ (511-j)*(m.down*(2*j+1)) :=
    Nat.mul_le_mul_left _ h
  have gap : (j+1)*no (fit m) j = (511-j)*(m.down*(2*j+1))+512*m.down := by
    rw [zero]
    have x : (511-j)+j=511 := by omega
    have y : (1023-2*j)+2*j=1023 := by omega
    grind
  have v : (511-j)*yes (fit m) j < (j+1)*no (fit m) j := by omega
  have split : 512*yes (fit m) j =
      (j+1)*yes (fit m) j + (511-j)*yes (fit m) j := by
    rw [←Nat.add_mul,show j+1+(511-j)=512 by omega]
  apply Nat.le_of_lt_succ
  apply (Nat.div_lt_iff_lt_mul s).mpr
  rw [split,total,Nat.mul_add]
  exact Nat.add_lt_add_left v _

theorem clipped (a b d x : Int) (hb : 0≤b) (more : b≤a) (hd : 0≤d) (hx : x≤d) :
    score a b d (2*d) ≤ score a b x (2*d) := by
  have p:=EdgeEvidence.clip_optimal b a d (2*d-x) hb more hd (by omega)
  have left : score b a d (2*d) = score a b d (2*d) := by unfold score; grind
  have right : score b a (2*d-x) (2*d) = score a b x (2*d) := by unfold score; grind
  rwa [left,right] at p

end TSPred.ComplementOdds
