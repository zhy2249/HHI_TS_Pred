module
public import TSPred.FixedQuality
@[expose] public section
namespace TSPred.CurveEnvelope

structure Box where
  lo : Rat
  hi : Rat
  deriving Repr, Inhabited

def holds (b : Box) (v : Rat) := b.lo≤v ∧ v≤b.hi
def exact (a : Rat) : Box := ⟨a,a⟩
def add (a b : Box) : Box := ⟨a.lo+b.lo,a.hi+b.hi⟩
def sub (a b : Box) : Box := ⟨a.lo-b.hi,a.hi-b.lo⟩
def scale (k : Rat) (a : Box) : Box :=
  if 0≤k then ⟨k*a.lo,k*a.hi⟩ else ⟨k*a.hi,k*a.lo⟩
def invert (a : Box) : Box := ⟨a.hi⁻¹,a.lo⁻¹⟩
def nonnegative (a : Box) : Box := ⟨max 0 a.lo,max 0 a.hi⟩

theorem hExact (v : Rat) : holds (exact v) v := by simp [exact,holds]
theorem hAdd {a b : Box} {x y : Rat} (aa : holds a x) (bb : holds b y) :
    holds (add a b) (x+y) := by unfold holds add at *;grind
theorem hSub {a b : Box} {x y : Rat} (aa : holds a x) (bb : holds b y) :
    holds (sub a b) (x-y) := by unfold holds sub at *;grind

theorem hScale {a : Box} {x : Rat} (aa : holds a x) (k : Rat) :
    holds (scale k a) (k*x) := by
  rcases aa with ⟨l,h⟩
  unfold scale;split
  · rename_i pos
    exact ⟨Rat.mul_le_mul_of_nonneg_left l pos,Rat.mul_le_mul_of_nonneg_left h pos⟩
  · rename_i neg
    have pos : 0≤ -k := by grind
    have t:=Rat.mul_le_mul_of_nonneg_left l pos
    have u:=Rat.mul_le_mul_of_nonneg_left h pos
    unfold holds;grind

theorem invOrder {x y : Rat} (pos : 0<x) (le : x≤y) : y⁻¹≤x⁻¹ := by
  have py : 0<y := by grind
  have n : 0≤y⁻¹ := by have h:=Rat.inv_pos.mpr py;grind
  apply Rat.le_of_mul_le_mul_right (hc:=pos)
  have h:=Rat.mul_le_mul_of_nonneg_left le n
  rw [Rat.inv_mul_cancel y (by grind)] at h
  rw [Rat.inv_mul_cancel x (by grind)]
  exact h

theorem hInv {a : Box} {x : Rat} (low : 0<a.lo) (aa : holds a x) : holds (invert a) x⁻¹ := by
  exact ⟨invOrder (by have h:=aa.1;grind) aa.2,invOrder low aa.1⟩

theorem hPositive {a : Box} {x : Rat} (aa : holds a x) : holds (nonnegative a) (max 0 x) := by
  unfold holds nonnegative at *;grind

def harmonic (u v a b : Rat) := (u+v)*(u*a⁻¹+v*b⁻¹)⁻¹

def harmonicBox (u v : Rat) (a b : Box) : Box :=
  scale (u+v) (invert (add (scale u (invert a)) (scale v (invert b))))

theorem hHarmonic {a b : Box} {x y u v : Rat} (xa : holds a x) (yb : holds b y)
    (al : 0<a.lo) (bl : 0<b.lo) (up : 0<u) (vp : 0<v) :
    holds (harmonicBox u v a b) (harmonic u v x y) := by
  have ax:=hInv al xa
  have byy:=hInv bl yb
  have den:=hAdd (hScale ax u) (hScale byy v)
  have ah : 0<a.hi := by have h:=xa.1;have k:=xa.2;grind
  have bh : 0<b.hi := by have h:=yb.1;have k:=yb.2;grind
  have positive : 0<(add (scale u (invert a)) (scale v (invert b))).lo := by
    simp [add,scale,invert,(show 0≤u by grind),(show 0≤v by grind)]
    have h:=Rat.mul_pos up (Rat.inv_pos.mpr ah)
    have j:=Rat.mul_pos vp (Rat.inv_pos.mpr bh)
    grind
  exact hScale (hInv positive den) _

def halfLo (b : Box) : Box := ⟨b.lo,(b.lo+b.hi)/2⟩
def halfHi (b : Box) : Box := ⟨(b.lo+b.hi)/2,b.hi⟩

theorem cover (b : Box) (x : Rat) (mem : holds b x) :
    holds (halfLo b) x ∨ holds (halfHi b) x := by
  by_cases h : x≤(b.lo+b.hi)/2
  · exact Or.inl ⟨mem.1,h⟩
  · have t : (b.lo+b.hi)/2≤x := by grind
    exact Or.inr ⟨t,mem.2⟩

/-- The ordinary positive-secant endpoint of the project's PCHIP is
    max(0, c*s-d*t), so endpoint clipping is part of the enclosure. -/
def edge (c d : Rat) (s t : Box) := nonnegative (sub (scale c s) (scale d t))

theorem hEdge {s t : Box} {x y : Rat} (a : holds s x) (b : holds t y) (c d : Rat) :
    holds (edge c d s t) (max 0 (c*x-d*y)) := hPositive (hSub (hScale a c) (hScale b d))

def segment (h : Rat) (a b sa sb : Box) :=
  add (scale (h/2) (add a b)) (scale (h*h/12) (sub sa sb))

theorem hSegment {a b sa sb : Box} {x y m n : Rat} (h : Rat) (aa : holds a x) (bb : holds b y)
  (cc : holds sa m) (dd : holds sb n) :
  holds (segment h a b sa sb) ((h/2)*(x+y)+(h*h/12)*(m-n)) := hAdd (hScale (hAdd aa bb) _) (hScale (hSub cc dd) _)

end TSPred.CurveEnvelope
