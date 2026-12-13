module
public import TSPred.PrefixMixture
public import TSPred.EdgeEvidence
@[expose] public section
namespace TSPred.DirectionalBracket

/-- b is the R82 row after the causal spatial edge correction alone.
    q is the same edge correction applied after the R85 bracket row.
    The selected bin is known only after the prediction. -/
structure Pair where
  b : Nat
  q : Nat
  deriving Inhabited

def direction (e : Pair) := decide (e.b<e.q)
def key (carry : Bool) (poc layer : Nat) (e : Pair) :=
  (if carry then ((poc-1)/32,layer) else (poc,0),direction e)

abbrev Key := (Nat × Nat) × Bool
abbrev Model := Key → Int
def init : Model := fun _ => 0

def predict (m : Model) (table : Nat → Nat) (id : Key) (e : Pair) :=
  CausalGate.forecast table (m id) e.b e.q

def update (m : Model) (id : Key) (p : Nat → Bool → Nat) (e : Pair) (bit : Bool) : Model :=
  fun i => if i=id then CausalGate.advance (m id) (p e.b bit) (p e.q bit) else m i

theorem disjoint (m : Model) (id other : Key) (p : Nat → Bool → Nat) (e : Pair) (bit : Bool)
    (h : other≠id) : update m id p e bit other=m other := by simp [update,h]

theorem distinct (carry : Bool) (p t l r : Nat) (a b : Pair) (x : a.b<a.q) (y : b.q≤b.b) :
    key carry p t a≠key carry l r b := by
  simp [key,direction,x, Nat.not_lt.mpr y]

theorem samePicture (p t u : Nat) (a : Pair) : key false p t a=key false p u a := rfl

theorem sublayer (p q t u : Nat) (a b : Pair) (h : t≠u) :
    key true p t a≠key true q u b := by simp [key,h]

theorem correctRange (m : Model) (table : Nat→Nat) (id : Key) (e : Pair)
    (b : e.b<512) (q : e.q<512) : predict m table id e<512 :=
  CausalGate.valid _ _ _ _ b q

theorem noChange (m : Model) (table : Nat→Nat) (id : Key) (e : Pair) (h : e.b=e.q) :
    predict m table id e=e.b := by
  unfold predict
  rw [←h,PrefixMixture.unchanged]

/-- Partition the realized, causally indexed symbols into the lists for
    each key. Using one shared denominator per pair, the unsmoothed
    numerator of each ideal half-and-half mixture is a+b. The global
    product is thus within one bit per key of a hindsight oracle that
    chooses each key's better expert. No independence of pictures.
    This identity precedes the real Q15, Q24 and range rounding. -/
abbrev Path := List (Nat × Nat)
def mixture (xs : Path) := CausalGate.product xs 1 1
def best (xs : Path) := max (xs.map Prod.fst).prod (xs.map Prod.snd).prod

theorem budget (groups : List Path) :
    (groups.map best).prod ≤ (groups.map mixture).prod := by
  induction groups with
  | nil => simp
  | cons xs gs ih =>
    simp only [List.map_cons,List.prod_cons]
    exact Nat.mul_le_mul (CausalGate.protected_path xs) ih

/-- Price attribution when the original spatial map is held fixed.
    always = bracket followed by edge, bypass = edge applied directly.
    The bracket/edge interaction is measured rather than ignored. -/
theorem interaction (raw bracket bypass always realized : Int) :
    realized-raw = (bypass-raw) + (bracket-raw) +
      ((always-bracket)-(bypass-raw)) + (realized-always) := by omega

end TSPred.DirectionalBracket
