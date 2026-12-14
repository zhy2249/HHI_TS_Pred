module
public import TSPred.StrongNeighbour
@[expose] public section
namespace TSPred.StrengthEnvelope
open BracketOdds (Mass score)
open ModeSelection (Fee change yes no upper below best)

/-- The nonzero-vote strength probabilities in the target-zero and
    target-one populations are constrained to be nondecreasing. When
    the rates cross, both coordinates pool. This is the exact solution
    on the common integer grid of denominator a+b+c+d. -/
theorem pooling (a b c d x y : Int) (p : 0≤a+b) (q : 0≤c+d)
    (crossed : c*b≤a*d) (ordered : x≤y) :
    let n:=a+b+c+d
    let k:=a+c
    score a b k n+score c d k n ≤ score a b x n+score c d y n := by
  have first:=Int.mul_nonneg p (SuffixPool.square (x-(a+c)))
  have last:=Int.mul_nonneg q (SuffixPool.square (y-(a+c)))
  have mid:=Int.mul_nonneg (show 0≤a*d-c*b by omega) (show 0≤y-x by omega)
  let n:=a+b+c+d
  let k:=a+c
  have eq : score a b x n+score c d y n - (score a b k n+score c d k n) =
      (a+b)*(x-k)^2+(c+d)*(y-k)^2+2*((a*d-c*b)*(y-x)) := by
    unfold n k score
    grind
  change score a b k n+score c d k n ≤ score a b x n+score c d y n
  unfold k at eq ⊢
  omega

def ordered (t z : StrongNeighbour.Votes) (k h : Nat) : Mass :=
  if t.a*z.b ≤ z.a*t.b then ⟨1,1⟩ else StrongNeighbour.law t z k h

def flip (a : Mass) : Mass := ⟨a.down,a.up⟩
def rev (i : Nat) := 511-i
def down (a b : Mass) := decide (a.up<a.down ∧ b.up<b.down)
def robust (fees : Nat → Fee) (a b : Mass) (j : Nat) : Nat :=
  if down a b then best fees (upper a b) j
  else if down (flip a) (flip b) then rev (best fees (upper (flip a) (flip b)) (rev j))
  else j

theorem bounded (fees : Nat → Fee) (a b : Mass) (j : Nat) (h : j<512) :
    robust fees a b j<512 := by
  unfold robust best
  split
  · exact Nat.lt_of_le_of_lt (ModeSelection.minimum _ _).1 h
  · split
    · unfold rev; omega
    · exact h

theorem mirrored (fees : Nat → Fee) (m : Mass) (j q : Nat) (hj : j<512) (hq : q<512)
    (mirror : ∀ i, i<512 → fees (rev i)=(fees i).swap) :
    change (yes (flip m) (rev j)) (no (flip m) (rev j)) (fees (rev j)) (fees (rev q)) =
      change (yes m j) (no m j) (fees j) (fees q) := by
  have a : yes (flip m) (rev j)=no m j := by
    unfold yes no flip BracketOdds.yes BracketOdds.no rev
    rw [show 2*(511-j)+1=1023-2*j by omega]
  have b : no (flip m) (rev j)=yes m j := by
    unfold yes no flip BracketOdds.yes BracketOdds.no rev
    rw [show 1023-2*(511-j)=2*j+1 by omega]
  rw [a,b,mirror j hj,mirror q hq]
  simp [change,ModeSelection.risk,Int.add_comm]

/-- The same minimax theorem used for downward moves applies to an
    upward move via the exact symmetry of the 512 Q15 row charges. -/
theorem upward (fees : Nat → Fee) (x m : Mass) (j t : Nat) (hj : j<512) (ht : j≤t ∧ t<512)
    (odds : below (flip x) (flip m))
    (mirror : ∀ i, i<512 → fees (rev i)=(fees i).swap)
    (mono : ∀ i l, i≤l → l<512 → (fees i).1 ≤ (fees l).1 ∧ (fees l).2 ≤ (fees i).2) :
    change (yes x j) (no x j) (fees j) (fees (rev (best fees (flip m) (rev j)))) *
        (yes m j+no m j) ≤ change (yes m j) (no m j) (fees j) (fees t)*(yes x j+no x j) := by
  let i:=best fees (flip m) (rev j)
  have hi : i≤rev j := (ModeSelection.minimum _ _).1
  have hs : rev j<512 := by unfold rev; omega
  have mul (z : Mass) : yes (flip z) (rev j)+no (flip z) (rev j) = yes z j+no z j := by
    unfold yes no flip BracketOdds.yes BracketOdds.no rev
    rw [show 2*(511-j)+1=1023-2*j by omega,show 1023-2*(511-j)=2*j+1 by omega]
    exact Int.add_comm _ _
  have step:=ModeSelection.minimax fees (flip x) (flip m) (rev j) (rev t)
    (by unfold rev;omega) odds (fun u p=>mono u (rev j) p hs)
  have ep:=mirrored fees x j (rev i) hj (by unfold rev;omega) mirror
  rw [show rev (rev i)=i by unfold rev at *;omega] at ep
  rw [mul,mul,mirrored fees m j t hj ht.2 mirror] at step
  unfold i at ep
  rw [ep] at step
  exact step

/-- Signed Q15 decomposition for the charge increments under symbols 0
    and 1. p is the native odd midpoint numerator, bit is the 0/1 label. -/
theorem record (p bit d0 d1 : Int) :
    1024*(d0+bit*(d1-d0)) =
    ((1024-p)*d0+p*d1)+(1024*bit-p)*(d1-d0) := by grind

/-- The centered interaction is the charge due to covariance between
    the row change and the native residual, independently of a common
    residual shift across a picture/stage/active-count cell. -/
def centered (n total residual contrast : Int) := n*total-residual*contrast
theorem levelInvariant (n t r h d : Int) :
    centered n (t+d*h) (r+d*n) h=centered n t r h := by unfold centered; grind

end TSPred.StrengthEnvelope
