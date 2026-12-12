module
public import TSPred.TemporalRank
@[expose] public section
namespace TSPred.HistoryProjection

structure Mass where
  less : Nat
  equal : Nat
  more : Nat
  deriving Repr

def weight (m : Mass) := m.less+m.equal+m.more
def ones (m : Mass) (lo base hi : Nat) :=
  m.less*(2*lo+1)+m.equal*(2*base+1)+m.more*(2*hi+1)

/-- The hidden teacher state is integrated out without observing the current
    bin. Its probabilities and all three native rows use a common denominator. -/
def projected (m : Mass) (lo base hi : Nat) :=
  if weight m=0 then base else min 511 (ones m lo base hi/(2*weight m))

theorem native_identity (m : Mass) (j : Nat) (h : j<512) : projected m j j j=j := by
  unfold projected
  by_cases hz : weight m=0
  · simp [hz]
  · simp only [hz,↓reduceIte]
    have hw : 0<weight m := by omega
    have eq : ones m j j j= (2*weight m)*j+weight m := by unfold ones weight;grind
    have small : weight m < 2*weight m := by omega
    rw [eq,Nat.mul_add_div (by omega : 0<2*weight m),Nat.div_eq_of_lt small]
    omega

def price (u : Int) (c₀ c₁ : Int) := (1024-u)*c₀+u*c₁

/-- All three fractional-price columns of the hidden teacher can be replaced
    by one sum of masses, even for the codec's rounded 512-row cost table. -/
theorem collapse (a b c u v w c₀ c₁ : Int) :
    a*price u c₀ c₁+b*price v c₀ c₁+c*price w c₀ c₁ =
     (1024*(a+b+c)-(a*u+b*v+c*w))*c₀+(a*u+b*v+c*w)*c₁ := by
  unfold price;grind

/-- Within an integer cell of width 2W, its centre W minimizes squared
    distance to every other legal probability midpoint, including a tie. -/
theorem nearest_cell (w e k : Int) (hw : 0<w) (lo : 0≤e) (hi : e<2*w) :
    (e-w)^2 ≤ (e-w-2*w*k)^2 := by
  have eq : (e-w-2*w*k)^2-(e-w)^2=4*(w*k)*(w*k+w-e) := by grind
  by_cases kp : 0<k
  · have h := Int.mul_le_mul_of_nonneg_left (show 1≤k by omega) (show 0≤w by omega)
    simp only [Int.mul_one] at h
    have a : 0≤4*(w*k) := by apply Int.mul_nonneg <;> omega
    have b : 0≤w*k+w-e := by omega
    have := Int.mul_nonneg a b
    omega
  · by_cases zero : k=0
    · simp [zero]
    · have h := Int.mul_le_mul_of_nonneg_left (show k≤-1 by omega) (show 0≤w by omega)
      simp at h
      have a : 4*(w*k)≤0 := by omega
      have b : w*k+w-e≤0 := by omega
      have := Int.mul_nonneg_of_nonpos_of_nonpos a b
      omega

theorem one_bound (m : Mass) {l j h : Nat} (hl : l<512) (hj : j<512) (hh : h<512) :
    ones m l j h ≤ 1023*weight m := by
  have a:=Nat.mul_le_mul_left m.less (show 2*l+1≤1023 by omega)
  have b:=Nat.mul_le_mul_left m.equal (show 2*j+1≤1023 by omega)
  have c:=Nat.mul_le_mul_left m.more (show 2*h+1≤1023 by omega)
  unfold ones weight
  omega

def squared (a w row : Int) := (a-(2*row+1)*w)^2

theorem projected_minimizes (m : Mass) {l j h : Nat} (hl : l<512) (hj : j<512) (hh : h<512)
    (hw : 0<weight m) (other : Nat) :
    squared (ones m l j h) (weight m) (projected m l j h) ≤
    squared (ones m l j h) (weight m) other := by
  let a:=ones m l j h
  let w:=weight m
  let q:=a/(2*w)
  let e:=a%(2*w)
  have pw : 0<w := hw
  have p : 0<2*w := by omega
  have up : a≤1023*w := one_bound m hl hj hh
  have qlim : q<512 := (Nat.div_lt_iff_lt_mul p).2 (by omega)
  have exactRow : projected m l j h=q := by
    simp only [projected,show ¬weight m=0 by omega,↓reduceIte]
    change min 511 q=q
    omega
  have he : e<2*w := Nat.mod_lt a p
  have same : e+2*w*q=a := Nat.mod_add_div a (2*w)
  have lifted := congrArg Int.ofNat same
  simp only [Int.ofNat_eq_natCast,Int.natCast_add,Int.natCast_mul,Int.cast_ofNat_Int] at lifted
  have centre:=nearest_cell (w:Int) (e:Int) ((other:Int)-(q:Int)) (by omega) (by omega) (by omega)
  rw [exactRow]
  change squared (a:Int) (w:Int) (q:Int) ≤ squared (a:Int) (w:Int) (other:Int)
  unfold squared
  have left : (a:Int)-(2*(q:Int)+1)*(w:Int)=(e:Int)-(w:Int) := by grind
  have right : (a:Int)-(2*(other:Int)+1)*(w:Int)=(e:Int)-(w:Int)-2*(w:Int)*((other:Int)-(q:Int)) := by grind
  rw [left,right]
  exact centre

end TSPred.HistoryProjection
