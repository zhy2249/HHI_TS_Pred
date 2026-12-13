module
public import TSPred.ExposureShift
@[expose] public section
namespace TSPred.LumaSurvival

/-- Dual-tree 4:2:0 only. A site stores a two-bit peak code. We never
    use the chroma bits of the history byte to observe the current CBF. -/
def cell (z : Nat) := (z+1)/2
def span (pos size limit : Nat) := cell (min (pos+size) limit)-cell (min pos limit)
def extent (z : Nat) := (z+1)/2

theorem limit (p w d : Nat) (h : w≤32) : span p w d ≤ 16 := by
  unfold span cell
  omega

def present (x : Nat) := if x%4=0 then 0 else 1
def strong (x : Nat) := if x%4>1 then 1 else 0

theorem causal (x c : Nat) : present (x+4*c)=present x ∧ strong (x+4*c)=strong x := by
  have h : (x+4*c)%4=x%4 := by omega
  simp [present, strong, h]

theorem nested (x : Nat) : strong x ≤ present x ∧ present x ≤ 1 := by
  unfold strong present
  split <;> split <;> omega

def density (n hits : Nat) := (256*hits+n/2)/n

theorem densityBounds (a b n : Nat) (lo : a≤b) (hi : b≤n) (hn : 0<n) :
    density n a≤density n b ∧ density n b≤256 := by
  unfold density
  refine ⟨Nat.div_le_div_right (by omega), ?_⟩
  have h : (256*b+n/2)/n < 257 := by
    apply (Nat.div_lt_iff_lt_mul hn).mpr
    omega
  omega

/-- Unnormalised weighted covariance of two features after centering
    within a picture, stage and area. The previous scalar model supplies
    each diagonal and the two projected residuals. -/
structure Moment where
  first : ExposureShift.Moments := {}
  second : ExposureShift.Moments := {}
  product : Int := 0
  deriving Inhabited

def observe (m : Moment) (x z v e : Int) : Moment :=
  ⟨ExposureShift.observe m.first x v e,ExposureShift.observe m.second z v e,m.product+v*x*z⟩
def cross (m : Moment) := m.first.w*m.product - m.first.h*m.second.h

theorem crossIncrement (m : Moment) (x z v e : Int) :
    cross (observe m x z v e) - cross m =
      v*(m.first.w*x*z-x*m.second.h-z*m.first.h+m.product) := by
  unfold cross observe ExposureShift.observe
  grind

structure Gram where
  a : Int
  b : Int
  c : Int
  u : Int
  v : Int
  deriving Inhabited, Repr

def terms (m : Moment) : Gram :=
  ⟨ExposureShift.norm m.first,cross m,ExposureShift.norm m.second,
    ExposureShift.cov m.first,ExposureShift.cov m.second⟩
def plus (g h : Gram) : Gram := ⟨g.a+h.a,g.b+h.b,g.c+h.c,g.u+h.u,g.v+h.v⟩
def quadratic (g : Gram) (x y : Int) := g.a*x*x + 2*g.b*x*y + g.c*y*y
def loss (g : Gram) (d x y : Int) :=
  quadratic g x y - 2*PrefixInnovation.M*d*(g.u*x+g.v*y)

/-- For one pair of events, use their true Q10 residuals e,f and
    variances v,w. No prediction cost from another picture enters. -/
theorem pair (x y z t v w e f k l : Int) :
    let g:=terms (observe (observe {} x y v e) z t w f)
    loss g 1 k l =
      v*w*(k*(x-z)+l*(y-t))^2 - 2*PrefixInnovation.M*(w*e-v*f)*(k*(x-z)+l*(y-t)) := by
  simp only [loss,quadratic,terms,cross,observe,ExposureShift.observe,ExposureShift.norm,ExposureShift.cov]
  grind

def psd (g : Gram) := 0≤g.a ∧ 0≤g.c ∧ g.b*g.b≤g.a*g.c

theorem nonneg (g : Gram) (x y : Int) (h : psd g) : 0≤quadratic g x y := by
  obtain ⟨ha,hc,hb⟩:=h
  by_cases hp : g.a=0
  · have hb0 : g.b=0 := by
      rw [hp, Int.zero_mul] at hb
      rcases Int.lt_trichotomy g.b 0 with hn|hz|hn
      · have := Int.mul_pos_of_neg_of_neg hn hn; omega
      · exact hz
      · have := Int.mul_pos hn hn; omega
    have := Int.mul_nonneg hc (SuffixPool.square y)
    unfold quadratic
    rw [hp,hb0]
    grind
  have det:=Int.mul_nonneg (show 0≤g.a*g.c-g.b*g.b by omega) (SuffixPool.square y)
  have sq:=SuffixPool.square (g.a*x+g.b*y)
  have same : g.a * quadratic g x y =
      (g.a*x+g.b*y)^2+(g.a*g.c-g.b*g.b)*y^2 := by unfold quadratic;grind
  by_cases bad : quadratic g x y < 0
  · have := Int.mul_lt_mul_of_pos_left bad (show 0<g.a by omega)
    omega
  · omega

structure Fit where
  d : Int
  x : Int
  y : Int
  deriving Inhabited, Repr
def dx (g : Gram) (z : Fit) := g.a*z.x+g.b*z.y-PrefixInnovation.M*z.d*g.u
def dy (g : Gram) (z : Fit) := g.b*z.x+g.c*z.y-PrefixInnovation.M*z.d*g.v

def certificate (g : Gram) (z : Fit) :=
  psd g ∧ 0<z.d ∧ 0≤z.x ∧ 0≤z.y ∧ 0≤dx g z ∧ 0≤dy g z ∧
  dx g z*z.x=0 ∧ dy g z*z.y=0

theorem decomposition (g : Gram) (z t : Fit) :
    z.d^2*loss g t.d t.x t.y - t.d^2*loss g z.d z.x z.y =
    quadratic g (z.d*t.x-t.d*z.x) (z.d*t.y-t.d*z.y) +
    2*t.d*(z.d*(dx g z*t.x+dy g z*t.y)-t.d*(dx g z*z.x+dy g z*z.y)) := by
  unfold loss quadratic dx dy
  grind

/-- The certificate is checked from the actual accumulated moments.
    This minimum is over nonnegative rational slopes. The Q32 slopes
    used in the decoder are rounded and priced separately. -/
theorem optimum (g : Gram) (z t : Fit) (h : certificate g z)
    (hd : 0<t.d) (hx : 0≤t.x) (hy : 0≤t.y) :
    t.d^2*loss g z.d z.x z.y ≤ z.d^2*loss g t.d t.x t.y := by
  obtain ⟨p,d,_,_,a,b,c,e⟩:=h
  have q:=nonneg g (z.d*t.x-t.d*z.x) (z.d*t.y-t.d*z.y) p
  have r:=Int.mul_nonneg (show 0≤2*t.d by omega)
    (Int.mul_nonneg (show 0≤z.d by omega)
      (Int.add_nonneg (Int.mul_nonneg a hx) (Int.mul_nonneg b hy)))
  have eq:=decomposition g z t
  rw [c,e] at eq
  simp only [Int.add_zero,Int.mul_zero,Int.sub_zero] at eq
  omega

def rounded (a d : Int) := (2*a+d)/(2*d)

theorem precision (a d : Int) (hd : 0<d) :
    -d < 2*(d*rounded a d-a) ∧ 2*(d*rounded a d-a) ≤ d := by
  have hi := Int.emod_lt_of_pos (2*a+d) (show 0<2*d by omega)
  have lo := Int.emod_nonneg (2*a+d) (show 2*d≠0 by omega)
  have eq := Int.emod_add_mul_ediv (2*a+d) (2*d)
  unfold rounded
  rw [Int.mul_assoc] at eq
  omega

theorem box (d x y : Int) (hx : -d≤x ∧ x≤d) (hy : -d≤y ∧ y≤d) :
    -d*d ≤ x*y ∧ x*y ≤ d*d := by
  have hd : 0≤d := by omega
  have l:=Int.mul_le_mul_of_nonneg_left hx.1 hd
  have h:=Int.mul_le_mul_of_nonneg_left hx.2 hd
  by_cases sx : 0≤x
  · have a:=Int.mul_le_mul_of_nonneg_left hy.1 sx
    have b:=Int.mul_le_mul_of_nonneg_left hy.2 sx
    grind
  · have a:=Int.mul_le_mul_of_nonneg_left hy.1 (show 0≤ -x by omega)
    have b:=Int.mul_le_mul_of_nonneg_left hy.2 (show 0≤ -x by omega)
    grind

theorem zeroRounded (x d f : Int) (hd : 0<d) (h : f*x=0) : f*rounded x d=0 := by
  by_cases hf : f=0
  · simp [hf]
  have hx : x=0 := (Int.mul_eq_zero.mp h).resolve_left hf
  rw [hx,show rounded 0 d=0 by
        unfold rounded
        apply Int.ediv_eq_zero_of_lt <;> omega,Int.mul_zero]

/-- An explicit bound for rounding both rational coordinates to integer
    slopes. The factor four avoids a floating point square root. This is
    a bound on the stated surrogate, not on entropy-coder output length. -/
theorem roundingCost (g : Gram) (z : Fit) (h : certificate g z) :
    4*(z.d^2*loss g 1 (rounded z.x z.d) (rounded z.y z.d)-loss g z.d z.x z.y) ≤
    (g.a+g.c+2*(g.b.natAbs:Int))*(z.d*z.d) := by
  obtain ⟨⟨ha,hc,_⟩,d,_,_,_,_,cx,cy⟩:=h
  let u:=rounded z.x z.d
  let v:=rounded z.y z.d
  let x:=2*(z.d*u-z.x)
  let y:=2*(z.d*v-z.y)
  have px:=precision z.x z.d d
  have py:=precision z.y z.d d
  have hx : -z.d≤x ∧ x≤z.d := ⟨Int.le_of_lt px.1,px.2⟩
  have hy : -z.d≤y ∧ y≤z.d := ⟨Int.le_of_lt py.1,py.2⟩
  have aa:=Int.mul_le_mul_of_nonneg_left (box _ _ _ hx hx).2 ha
  have cc:=Int.mul_le_mul_of_nonneg_left (box _ _ _ hy hy).2 hc
  have bb : g.b*(x*y) ≤ (g.b.natAbs:Int)*(z.d*z.d) := by
    by_cases p : 0≤g.b
    · rw [show (g.b.natAbs:Int)=g.b by omega]
      exact Int.mul_le_mul_of_nonneg_left (box _ _ _ hx hy).2 p
    · have b:=Int.mul_le_mul_of_nonneg_left (box _ _ _ hx hy).1 (show 0≤ -g.b by omega)
      rw [show (g.b.natAbs:Int)= -g.b by omega]
      grind
  have eq:=decomposition g z ⟨1,u,v⟩
  dsimp only at eq
  have ux : dx g z*u=0 := zeroRounded _ _ _ d cx
  have vy : dy g z*v=0 := zeroRounded _ _ _ d cy
  rw [ux,vy,cx,cy] at eq
  have r : 4*(z.d^2*loss g 1 u v - loss g z.d z.x z.y)=quadratic g x y := by
    unfold quadratic at *
    unfold x y
    grind
  change 4*(z.d^2*loss g 1 u v - loss g z.d z.x z.y) ≤ _
  rw [r]
  unfold quadratic
  grind

structure State where
  first : ExposureShift.Centroid := {}
  second : ExposureShift.Centroid := {}
  deriving Inhabited

def step (s : State) (j n a b : Nat) (u v : Int) : State × Nat :=
  let x:=density n a
  let z:=density n b
  let vj:=ExposureShift.variance j
  let h:=ExposureShift.add s.first x vj
  let t:=ExposureShift.add s.second z vj
  let w:=u*ExposureShift.signal h x + v*ExposureShift.signal t z
  (⟨h,t⟩,BracketOdds.tilt (ExposureShift.odds w) j)

theorem safe (j : Nat) (hj : j<512) (x y u v : Int)
    (hx : -640≤x ∧ x≤640) (hy : -640≤y ∧ y≤640)
    (hu : 0≤u ∧ u≤2^24) (hv : 0≤v ∧ v≤2^24) :
    let m:=ExposureShift.odds (u*x+v*y)
    BracketOdds.tilt m j<512 ∧ 512*BracketOdds.yes m j < 2^64 ∧ BracketOdds.total m j < 2^64 := by
  have a:=Int.mul_le_mul_of_nonneg_left hx.1 hu.1
  have b:=Int.mul_le_mul_of_nonneg_left hx.2 hu.1
  have c:=Int.mul_le_mul_of_nonneg_left hy.1 hv.1
  have d:=Int.mul_le_mul_of_nonneg_left hy.2 hv.1
  dsimp only
  exact ⟨BracketOdds.row_valid _ _ hj (by unfold ExposureShift.odds; simp; omega),
    BracketOdds.wide _ _ hj (by unfold ExposureShift.odds; simp;omega) (by unfold ExposureShift.odds; simp;omega)⟩

end TSPred.LumaSurvival
