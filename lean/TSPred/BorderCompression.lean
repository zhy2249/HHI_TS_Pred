module
public import TSPred.BorderMix
@[expose] public section
namespace TSPred.BorderCompression
open BracketOdds

/-- For target row q and input j, the closed lower end of the
    valid odds interval, in homogeneous coordinates. -/
def threshold (j q : Nat) : Mass := ⟨q*(1023-2*j),(512-q)*(2*j+1)⟩
def le (a b : Mass) := a.up*b.down ≤ b.up*a.down

theorem lower (j q : Nat) (m : Mass) (hj : j<512) (hq : q≤512) (hm : 0<m.down) :
    q≤tilt m j ↔ le (threshold j q) m := by
  have t : 0<total m j := by
    have a : 0<no m j := Nat.mul_pos hm (by omega)
    unfold total
    omega
  have h : 512=q+(512-q) := by omega
  rw [tilt,Nat.le_div_iff_mul_le t]
  conv => lhs; rhs; lhs; rw [h]
  rw [total,Nat.mul_add,Nat.add_mul,Nat.add_le_add_iff_left]
  simp only [yes,no,le,threshold,Nat.mul_comm,Nat.mul_left_comm,Nat.mul_assoc]

theorem bounds (j q : Nat) (hj : j<512) (hq : q<512) :
    let c:=threshold j q
    c.up<2^19 ∧ 0<c.down ∧ c.down<2^19 := by
  have p:=Nat.mul_le_mul (Nat.le_of_lt hq) (show 1023-2*j≤1023 by omega)
  have r:=Nat.mul_le_mul (show 512-q≤512 by omega) (show 2*j+1≤1023 by omega)
  have b:=Nat.mul_pos (show 0<512-q by omega) (show 0<2*j+1 by omega)
  simp only [threshold]
  omega

theorem transfer (m v : Mass) (j : Nat) (hj : j<512)
    (hm : 0<m.down) (hv : 0<v.down)
    (maximal : le (threshold j (tilt m j)) v) (below : le v m) :
    tilt v j=tilt m j := by
  have tr {a b c : Mass} (s : le a b) (t : le b c) (h : 0<b.down) : le a c := by
    unfold le at *
    apply Nat.le_of_mul_le_mul_right _ h
    calc
      _ = a.up*b.down*c.down := by ac_rfl
      _ ≤ b.up*a.down*c.down := Nat.mul_le_mul_right _ s
      _ = b.up*c.down*a.down := by ac_rfl
      _ ≤ c.up*b.down*a.down := Nat.mul_le_mul_right _ t
      _ = _ := by ac_rfl
  have a:=row_valid m j hj hm
  have b:=row_valid v j hj hv
  have lo:=(lower j _ v hj (Nat.le_of_lt a) hv).mpr maximal
  have hi:=(lower j (tilt v j) m hj (Nat.le_of_lt b) hm).mpr
    (tr ((lower j _ v hj (Nat.le_of_lt b) hv).mp (Nat.le_refl _)) below hv)
  omega

def small (m : Nat) : Mass := if m=1 then ⟨103545,156281⟩ else ⟨30739,99091⟩

theorem range (m j : Nat) (hj : j<512) :
    tilt (small m) j<512 ∧ 512*yes (small m) j<2^64 ∧ total (small m) j<2^64 := by
  have a : 0<(small m).down := by unfold small;split <;> decide
  have b : (small m).up<2^40 := by unfold small;split <;> decide
  have c : (small m).down<2^40 := by unfold small;split <;> decide
  exact ⟨row_valid _ _ hj a,wide _ _ hj b c⟩

end TSPred.BorderCompression
