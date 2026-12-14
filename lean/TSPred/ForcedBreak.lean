module
public import TSPred.VoteIncidence
@[expose] public section
namespace TSPred.ForcedBreak
open BracketOdds
open SilentTrials (far zero)

/-- Each valid side with near silence and far activity is a
    transition. If k near neighbours are skips, at most f of them
    can still have a silent far endpoint. -/
def breaks (l : Int) := NearResidual.near l - far l
def forced (l t : Int) (k : Nat) := k - (far l+far t)
theorem lower (l t : Int) (k : Nat) (h : k≤zero l t) :
    forced l t k ≤ breaks l + breaks t := by
  unfold forced breaks
  unfold zero at h
  omega

/-- If near assignments are unknown, at most s of the k votes
    can be on unchanged silent sides. This gives the sharper count
    k-s when the intersection of silent endpoints is known. -/
def shared (l : Int) := min (NearResidual.near l) (far l)
theorem sharpen (l t : Int) (k : Nat) (h : k≤zero l t) :
    let s:=shared l + shared t
    k=min k s + (k-s) ∧ k-s≤breaks l+breaks t ∧ forced l t k≤k-s := by
  unfold shared forced breaks
  unfold zero at h
  omega

def assign (l t : Int) (k : Nat) := k-(shared l+shared t)
def supported (l t : Int) (k x y : Nat) :=
  x≤NearResidual.near l ∧ y≤NearResidual.near t ∧ x+y=k
def changed (l t : Int) (x y : Nat) := (x-far l)+(y-far t)

theorem minimum (l t : Int) (k x y : Nat) (h : supported l t k x y) :
    assign l t k ≤ changed l t x y := by
  unfold supported at h
  unfold assign shared changed
  omega

theorem attainable (l t : Int) (k : Nat) (h : k≤zero l t) :
    ∃ x y, supported l t k x y ∧ changed l t x y=assign l t k := by
  let x:=min k (shared l)+min (assign l t k) (NearResidual.near l-shared l)
  refine ⟨x,k-x,?_⟩
  unfold supported changed x assign shared
  unfold zero at h
  omega

theorem crossOnly (l t : Int) (k : Nat) (h : k≤zero l t)
    (more : assign l t k>forced l t k) :
    k=1 ∧ zero l t=1 ∧ far l+far t=1 ∧ shared l+shared t=0 ∧ forced l t k=0 := by
  have x:=NearResidual.bit l
  have y:=NearResidual.bit t
  have one (m : Int) : far m≤1 := by unfold far;split <;> omega
  have a:=one l
  have b:=one t
  unfold assign shared forced at more
  unfold zero at h
  unfold zero shared forced
  omega

/-- Only two observed sides and k=1,2. Index m=0 is the equal
    far-count control. Positive excess far silence is excluded. -/
def key (l t : Int) (k : Nat) : Option (Nat × Nat) :=
  if l<0 ∨ t<0 ∨ k=0 ∨ k>2 ∨ k>zero l t ∨ far l+far t>k then none
  else some (k-1,forced l t k)

theorem valid (l t : Int) (k g m : Nat) (h : key l t k=some (g,m)) :
    g<2 ∧ m≤2 ∧ k=g+1 ∧ k=m+far l+far t ∧ m≤breaks l+breaks t := by
  unfold key at h
  split at h
  · contradiction
  simp only [Option.some.injEq,Prod.mk.injEq] at h
  have a:=lower l t k (by omega)
  unfold forced at *
  omega

/-- skip and non-skip discordance in forced and neutral populations.
    Multiplying the two populations by distinct per-context baseline
    rates cancels their common odds offset within each pair. -/
structure Group where
  neutral : Mass := seed
  one : Mass := seed
  deriving Inhabited

def add (v : Group) (m j : Nat) (b : Bool) :=
  if m=0 then {v with neutral:=train v.neutral j b}
  else if m=1 then {v with one:=train v.one j b}
  else v

def matched (a : Group) : Mass :=
  ⟨a.one.up*a.neutral.down,a.one.down*a.neutral.up⟩
def plus (x y : Mass) : Mass := ⟨x.up+y.up,x.down+y.down⟩

theorem eliminate (r s u v a b c d : Nat)
    (one : a*s*v=b*r*u) (base : c*v=d*u) (nonzero : 0<v) :
    a*d*s=b*c*r := by
  apply Nat.eq_of_mul_eq_mul_right nonzero
  calc
    _ = (a*s*v)*d := by ac_rfl
    _ = (b*r*u)*d := by rw [one]
    _ = b*r*(d*u) := by ac_rfl
    _ = b*c*r*v := by rw [←base];ac_rfl

theorem combine (x y : Mass) (a b : Nat) (p : x.up*b=x.down*a) (q : y.up*b=y.down*a) :
    (plus x y).up*b=(plus x y).down*a := by
  simp only [plus,Nat.add_mul,p,q]

/-- Project the repeated negative evidence. With one forced vote
    the prior correction has already charged B/A. With two votes
    it also only charged B/A, so restore exactly one missing factor. -/
def twice (v : Mass) : Mass :=
  ⟨v.up^2*EdgeSurplus.full.down,v.down^2*EdgeSurplus.full.up⟩

theorem restore (x y a b : Nat) :
    (x^2*b)*b = (x*b)^2 ∧ (y^2*a)*a = (y*a)^2 := by grind

def parameter (r : Mass) (mode m : Nat) : Mass :=
  if m=0 then ⟨1,1⟩ else if m=1 ∨ mode=0 then r
  else if mode=1 then ⟨r.up^2,r.down^2⟩ else twice r

theorem legal (r : Mass) (mode m j : Nat) (lo : 0<r.up ∧ 0<r.down) (hj : j<512) :
    tilt (parameter r mode m) j<512 := by
  apply row_valid _ _ hj
  have s:=Nat.pow_pos lo.2 (n:=2)
  have t:=Nat.mul_pos s (show 0<EdgeSurplus.full.up by decide)
  unfold parameter twice
  split <;> first | exact lo.2 | decide | split <;> first | exact lo.2 | split <;> assumption

end TSPred.ForcedBreak
