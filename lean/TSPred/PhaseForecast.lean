module
public import TSPred.WindowCharge
@[expose] public section
namespace TSPred.PhaseForecast

/-- RA short windows with GOP=32 and intra period 64. Let i, b, u
    denote the leading intra, first inter endpoint and all remaining
    positions. The second endpoint is intra; the 31 other roles repeat. -/
def phase (initial inter interior : Int) := initial+inter+interior+initial+interior
def repeatGop (initial inter interior : Int) := initial+inter+interior+inter+interior

theorem roleSwap (i b u : Int) :
    phase i b u = 2*(i+b+u)-b ∧ repeatGop i b u = 2*(i+b+u)-i ∧
    phase i b u-repeatGop i b u=i-b := by unfold phase repeatGop;omega

/-- Physical delta in Q15 units is the sum of ideal prices, the SPS
    size, interval/renormalisation residual, alignment and escaping.
    Split the same-GOP error from changes in second-GOP role costs. -/
theorem priceGap (i b u observedPrefix observedSecond header predictedHeader
    interval shifts flush escapes : Int) :
    let p:=phase i b u+32768*predictedHeader
    32768*(shifts+header+flush+escapes)-p =
    (observedPrefix-(i+b+u))+(observedSecond-(i+u))+
    (interval-observedPrefix-observedSecond)+(32768*shifts-interval)+
      32768*(header-predictedHeader+flush+escapes) := by
  unfold phase
  omega

/-- When a syntax family's event count and average conditional charge
    both change, use the symmetric two-factor decomposition. Zero count
    is handled only with its true zero aggregate charge. -/
theorem exposure (n m p q : Rat) :
    2*(n*p-m*q)=(n-m)*(p+q)+(n+m)*(p-q) := by grind

def mean (n d : Int) := if n=0 then (0:Rat) else (d:Rat)/n
theorem recover (n d : Int) (empty : n=0 → d=0) : (n:Rat)*mean n d=d := by
  by_cases h : n=0
  · simp [h,empty h]
  · have pos : (n:Rat)≠0:=by exact_mod_cast h
    simp only [mean,h,↓reduceIte]
    grind

def coverage (n m d e : Int) := ((n:Rat)-m)*(mean n d+mean m e)/2
def response (n m d e : Int) := ((n:Rat)+m)*(mean n d-mean m e)/2

theorem split (n m d e : Int) (h : n=0 → d=0) (g : m=0 → e=0) :
    coverage n m d e + response n m d e = (d:Rat)-e := by
  have t:=exposure n m (mean n d) (mean m e)
  rw [recover n d h, recover m e g] at t
  unfold coverage response
  grind

/-- Count the impact of anchor drift once. Rates are represented in
    units of Q15 bits over unscaled physical anchor bits. -/
theorem ratioGap (b bh d dh : Int) :
    d*bh - dh*b = (d-dh)*bh - dh*(b-bh) := by grind

/-- The error due to both changes adds exactly to the cross product,
    even when the observed prefix differs from the 33-picture run. -/
theorem fullGap (b bh d dh coverage response oth : Int)
    (ledger : coverage+response+oth=d-dh) :
    d*bh-dh*b=coverage*bh+response*bh+oth*bh-dh*(b-bh) := by
  rw [ratioGap,←ledger]
  grind

end TSPred.PhaseForecast
