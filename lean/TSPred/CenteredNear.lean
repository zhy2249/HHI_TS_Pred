module
public import TSPred.NearResidual
public import TSPred.GeometricContrast
@[expose] public section
namespace TSPred.CenteredNear
open BracketOdds

/-- Only the contrast to the pooled intercept is retained. No first-order
    approximation of the odds or the CABAC midpoint is used. -/
def remove (m base : Mass) : Mass := ⟨m.up*base.down,m.down*base.up⟩

def scale (m : Mass) (u v : Nat) : Mass := ⟨u*m.up,v*m.down⟩

theorem cancel (m b : Mass) (u v : Nat) :
    remove (scale m u v) (scale b u v)=scale (remove m b) (u*v) (u*v) := by
  simp only [remove,scale]
  congr 1 <;> ac_rfl

theorem sameRow (m : Mass) (j z : Nat) (pos : z>0) :
    tilt (scale m z z) j = tilt m j := by
  have a : yes (scale m z z) j=z*yes m j := by
    unfold yes scale
    simp only [Nat.mul_assoc]
  have b : no (scale m z z) j=z*no m j := by
    unfold no scale
    simp only [Nat.mul_assoc]
  unfold tilt total
  rw [a,b,←Nat.mul_add,Nat.mul_left_comm 512 z,Nat.mul_div_mul_left _ _ pos]

theorem invariant (m b : Mass) (j u v : Nat) (p : u>0) (q : v>0) :
    tilt (remove (scale m u v) (scale b u v)) j = tilt (remove m b) j := by
  rw [cancel,sameRow _ _ _ (Nat.mul_pos p q)]

theorem monotone (a b global : Mass) (order : b.up*a.down≤a.up*b.down) :
    (remove b global).up*(remove a global).down ≤ (remove a global).up*(remove b global).down := by
  have h:=Nat.mul_le_mul_right (global.down*global.up) order
  simp only [remove]
  grind

/-- Zero aggregate difference in the unnormalised discordant masses.
    This statement is not zero change in the final rounded probabilities. -/
theorem centre (a b c : Mass) :
    let m : Mass:=⟨a.up+b.up+c.up,a.down+b.down+c.down⟩
    (remove a m).up+(remove b m).up+(remove c m).up =
    (remove a m).down+(remove b m).down+(remove c m).down := by
  simp only [remove]
  grind

theorem width (m : Mass) (j : Nat) (range : j<512) (hu : m.up<2^43) (hd : m.down<2^43) :
    512*yes m j < 2^63 ∧ total m j < 2^63 := by
  have a:=Nat.mul_le_mul (Nat.le_of_lt hu) (show 2*j+1≤1023 by omega)
  have b:=Nat.mul_le_mul (Nat.le_of_lt hd) (show 1023-2*j≤1023 by omega)
  unfold total yes no
  omega

end TSPred.CenteredNear
