module
public import TSPred.EdgeSupport
public import TSPred.ExposureShift
@[expose] public section
namespace TSPred.StrongNeighbour

/-- The earlier edge model already observes whether the component has
    nonzero support. Refine only active votes. For chroma use Cb OR Cr,
    since a joint chroma code can be stored in Cb alone. -/
def active (c v : Nat) := EdgeSupport.active (c+2) v
def strong (c v : Nat) :=
  if c=0 then decide (v%4≥2) else decide (v/4%4≥2 ∨ v/16%4≥2)

theorem nested (c v : Nat) : (strong c v).toNat ≤ (active c v).toNat := by
  unfold strong active EdgeSupport.active
  simp only [Bool.toNat]
  split <;> grind

def count (p : Nat → Nat → Bool) (c l t : Nat) := (p c l).toNat+(p c t).toNat
def slot (k h : Nat) := if k=0 then 0 else if k=1 then 1+h else 3+h
theorem bounds (c l t : Nat) :
    let k:=count active c l t
    let h:=count strong c l t
    h≤k ∧ k≤2 ∧ slot k h≤5 := by
  have a:=nested c l
  have b:=nested c t
  have f (v : Bool) : v.toNat≤1 := by cases v <;> decide
  have x:=f (active c l)
  have y:=f (active c t)
  simp only [count,slot]
  grind

/-- Interior sites only. This is the exact R92 code after the two
    nonmissing binary support votes have been counted. -/
theorem previous (c l t : Nat) :
    EdgeSupport.code (c+2) (some l) (some t)=5-2*count active c l t := by
  simp only [EdgeSupport.code,EdgeSupport.vote,count,active]
  cases EdgeSupport.active (c+2) l <;> cases EdgeSupport.active (c+2) t <;> decide

/-- A and B are discordant strong and weak votes. In the independent
    model, k active neighbours give binomial mass for h strong ones.
    We only need k=1 and k=2. -/
structure Votes where
  a : Nat := 512
  b : Nat := 512
  deriving Inhabited
def add (t : Votes) (k h w : Nat) : Votes := ⟨t.a+h*w,t.b+(k-h)*w⟩
def independent (t : Votes) (k h : Nat) :=
  if k=1 then (if h=0 then t.b else t.a)
  else if h=0 then t.b^2 else if h=1 then 2*t.a*t.b else t.a^2
def total (t : Votes) (k : Nat) := (t.a+t.b)^k

theorem sumOne (t : Votes) :
    independent t 1 0 + independent t 1 1 = total t 1 := by
  simp [independent,total,Nat.add_comm]

theorem sumTwo (t : Votes) :
    independent t 2 0 + independent t 2 1 + independent t 2 2 = total t 2 := by
  simp [independent,total]
  grind

theorem exchange (p q : Votes) (h : q.a*p.b ≤ p.a*q.b) :
    independent p 2 0 * independent q 2 1 ≤ independent p 2 1 * independent q 2 0 ∧
    independent p 2 1 * independent q 2 2 ≤ independent p 2 2 * independent q 2 1 := by
  have x:=Nat.mul_le_mul_left (2*p.b*q.b) h
  have y:=Nat.mul_le_mul_left (2*p.a*q.a) h
  simp [independent]
  grind

/-- For k=2 the observed factorial moment can expose dependence even if
    the marginal strong rate was estimated exactly. -/
theorem dependence (a b c : Int) :
    4*c*(a+b+c)-(b+2*c)^2 = 4*a*c-b^2 := by grind
theorem independentZero (t : Votes) :
    4*independent t 2 0*independent t 2 2=(independent t 2 1)^2 := by
  simp [independent]
  grind

/-- Remove a group-wide odds offset by conditioning the positive and
    negative discordant populations on their respective total masses. -/
def correction (yes no sy sn : Nat) : BracketOdds.Mass := ⟨yes*sn,no*sy⟩

/-- Each active-count stratum starts with one event (1024 units)
    distributed as k fair coins. Splitting by k therefore keeps the
    same regularization as the joint model. -/
def seed (i : Nat) : Nat := if i=3 ∨ i=5 then 256 else 512
def stratum (x : Nat → Nat) (k : Nat) :=
  if k=1 then x 1+x 2 else x 3+x 4+x 5
def votes (x : Nat → Nat) (k : Nat) : Votes :=
  if k=1 then ⟨x 2,x 1⟩ else ⟨x 4+2*x 5,x 4+2*x 3⟩
def pool (x : Nat → Nat) : Votes :=
  let p:=votes x 1
  let q:=votes x 2
  ⟨p.a+q.a,p.b+q.b⟩

theorem countVotes (x : Nat → Nat) (k : Nat) (hk : k=1 ∨ k=2) :
    (votes x k).a+(votes x k).b=k*stratum x k := by
  rcases hk with rfl|rfl <;> simp [votes,stratum] <;> omega

theorem fairSeed :
    stratum seed 1=1024 ∧ stratum seed 2=1024 ∧
    (pool seed).a=1536 ∧ (pool seed).b=1536 := by decide

def weight (j y : Nat) := if y=1 then 1023-2*j else 2*j+1

theorem residual (j : Nat) (hj : j<512) :
    weight j 1 + weight j 0 = 1024 := by simp [weight];omega

def joint (ys ns : Nat → Nat) (k h : Nat) :=
  correction (ys (slot k h)) (ns (slot k h)) (stratum ys k) (stratum ns k)

def law (p q : Votes) (k h : Nat) :=
  correction (independent p k h) (independent q k h) (total p k) (total q k)

def model (m : Nat) (ys ns : Nat → Nat) (k h : Nat) :=
  if m=0 then law (pool ys) (pool ns) k h
  else if m=1 then law (votes ys k) (votes ns k) k h
  else joint ys ns k h

theorem exactSingle (ys ns : Nat → Nat) (h : Nat) (b : h≤1) :
    model 1 ys ns 1 h=model 2 ys ns 1 h := by
  rcases (show h=0 ∨ h=1 by omega) with e|e <;>
    simp [model,law,votes,joint,slot,e,independent,total,stratum,Nat.add_comm]

theorem exchangeResidual (a b c : Int) :
    let n:=a+b+c
    let u:=b+2*c
    let v:=b+2*a
    4*n*a-v^2=4*a*c-b^2 ∧
    4*n*b-2*u*v= -2*(4*a*c-b^2) ∧
    4*n*c-u^2=4*a*c-b^2 := by
  dsimp
  grind

theorem agreesUnderIndependence (a b c : Int) (eq : 4*a*c=b^2) :
    4*(a+b+c)*a=(b+2*a)^2 ∧
    4*(a+b+c)*b=2*(b+2*c)*(b+2*a) ∧
    4*(a+b+c)*c=(b+2*c)^2 := by
  have t:=exchangeResidual a b c
  dsimp only at t
  omega
theorem commonScale (y z a b t u : Nat) :
    correction (t*y) (u*z) (t*a) (u*b) =
    ⟨t*u*(correction y z a b).up,t*u*(correction y z a b).down⟩ := by
  simp [correction];grind

theorem balancing (y z a b : Nat) :
    (correction y z a b).up*z*a=(correction y z a b).down*y*b := by
  simp [correction];grind

theorem bestDiscordance (y z a b : Nat) (hy : 0<y*b) (hz : 0<z*a) (x : Int) :
    let u : Int:=(correction y z a b).up
    let v : Int:=(correction y z a b).down
    BracketOdds.score u v u (u+v) ≤ BracketOdds.score u v x (u+v) :=
  BracketOdds.optimal _ _ _ (Int.ofNat_lt.mpr hy) (Int.ofNat_lt.mpr hz)

/-- The table is computed offline from exact integer masses. Online
    evaluation needs only a legal native row and an already visible key. -/
def predict (tab : Nat → BracketOdds.Mass) (j k h : Nat) :=
  if k=0 then j else BracketOdds.tilt (tab (slot k h)) j
theorem legal (t : Nat → BracketOdds.Mass) (j k h : Nat) (hj : j<512)
    (pos : ∀ i, 0<(t i).down) : predict t j k h < 512 := by
  unfold predict
  split
  · exact hj
  · exact BracketOdds.row_valid _ _ hj (pos _)

end TSPred.StrongNeighbour
