module
public import TSPred.BorderCompression
public import TSPred.ArithmeticCost
public import TSPred.PrefixMixture
@[expose] public section
namespace TSPred.BorderCodec
open BracketOdds
open BorderCompression (small)

/-- Entry to the R142 delta. R136 has already determined the
    base row using the footprint and temporal states. Masks are
    zero for absent sides, otherwise 1 + nearSilent + 2*farSilent. -/
structure Input where
  version : Nat
  left : Nat
  top : Nat
  k : Nat
  base : Nat

def count (l t k : Nat) :=
  if l=0 ∨ t=0 ∨ k=0 then 0 else
    let n:=(l-1)%2+(t-1)%2
    let f:=(l-1)/2+(t-1)/2
    if k≤n ∧ f<k then k-f else 0

theorem index (l t k : Nat) (hl : l<5) (ht : t<5) (hk : k≤2) :
    25*k+5*l+t<75 ∧ (25*k+5*l+t)/25=k ∧
    ((25*k+5*l+t)%25)/5=l ∧ (25*k+5*l+t)%5=t := by omega

theorem countAgreement : ∀ l t : Fin 5, ∀ k : Fin 3,
    let x:=(l.val:Int)-1
    let y:=(t.val:Int)-1
    count l t k = ((ForcedBreak.key x y k).getD (0,0)).2 ∧ count l t k ≤ 2 := by decide

def alt (i : Input) :=
  let m:=count i.left i.top i.k
  if i.version<142 ∨ m=0 then i.base else tilt (small m) i.base

def output (t : Nat→Nat) (s : Int) (i : Input) := CausalGate.forecast t s i.base (alt i)
def next (p : Nat→Bool→Nat) (s : Int) (i : Input) (y : Bool) :=
  if alt i=i.base then s else CausalGate.advance s (p i.base y) (p (alt i) y)

theorem legal (t : Nat→Nat) (s : Int) (i : Input) (hj : i.base<512) :
    output t s i<512 := by
  apply CausalGate.valid _ _ _ _ hj
  unfold alt
  dsimp only
  split
  · exact hj
  · exact (BorderCompression.range _ _ hj).1

theorem bypass (t : Nat→Nat) (p : Nat→Bool→Nat) (s : Int) (i : Input) (y : Bool)
    (old : i.version<142 ∨ count i.left i.top i.k=0) :
    output t s i=i.base ∧ next p s i y=s := by
  have h : alt i=i.base := by simp [alt,old]
  simp [output,next,h,PrefixMixture.unchanged]

theorem bounded (p : Nat→Bool→Nat) (s : Int) (i : Input) (y : Bool)
    (h : -(2^63)≤s ∧ s<2^63) :
    -(2^63)≤next p s i y ∧ next p s i y<2^63 := by
  unfold next
  split
  · exact h
  · exact CausalGate.saturated _ _ _

/-- The decoder uses the entire scaled 7-bit fractional range
    register. The unknown low bits cannot change which bin is read. -/
def readValue (r j v : Nat) : Bool :=
  if v < (r-lps j r)*128 then mps j else !(mps j)

theorem lowBits (r j code tail : Nat) (smallBits : tail<128) :
    readValue r j (128*code+tail)=BracketOdds.read j r code := by
  unfold readValue BracketOdds.read
  split <;> split <;> first | rfl | omega

def nextRange (r j : Nat) (y : Bool) :=
  let l:=lps j r
  let m:=r-l
  if y=mps j then (if m<256 then 2*m else m)
  else l*2^(ArithmeticCost.renormLps l)

theorem normalized (r j : Nat) (hr : 64≤r ∧ r≤510) (hj : j<512) (y : Bool) :
    64≤nextRange r j y ∧ nextRange r j y≤510 := by
  have a:=ArithmeticCost.next_range r j hr (by omega)
  simp only [nextRange,lps,Nat.add_comm _ 1]
  dsimp only at a
  split
  · exact a.2
  · exact a.1

/-- For any point in the emitted subinterval, both the native
    context and the additional Q15 state advance identically. This
    local theorem assumes a common incoming R136 row and grid, not
    a common outcome or a common next state. -/
theorem paired (t : Nat→Nat) (p : Nat→Bool→Nat) (s : Int) (i : Input)
    (prior : NativePartition.Model) (r inside tail : Nat) (y : Bool)
    (hj : i.base<512) (hr : 64≤r ∧ r≤510) (ht : tail<128)
    (emitted : inside<width (output t s i) r y) :
    let j:=output t s i
    let v:=128*(offset j r y + inside)+tail
    let decoded:=readValue r j v
    v<128*r ∧ decoded=y ∧ NativePartition.step prior decoded=NativePartition.step prior y ∧
    next p s i decoded=next p s i y ∧ nextRange r j decoded=nextRange r j y ∧
    64≤nextRange r j decoded ∧ nextRange r j decoded≤510 := by
  have ok:=legal t s i hj
  have a:=synchronized _ r inside y prior hr ok emitted
  dsimp only at *
  rw [lowBits _ _ _ _ ht,a.2.1]
  exact ⟨by omega,rfl,rfl,rfl,rfl,normalized r _ hr ok y⟩

end TSPred.BorderCodec
