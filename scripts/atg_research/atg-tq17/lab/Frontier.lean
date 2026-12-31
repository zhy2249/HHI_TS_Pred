import Std
namespace TQ17Frontier
-- Merge labels from the canonical prefix tree and a fixed suffix at a chosen junction.
abbrev Tag := Bool × Bool
def xor2 (u v:Tag):Tag:=(u.1 ^^ v.1,u.2 ^^ v.2)
def restore (winner before after0:Tag) := xor2 winner (xor2 before after0)
theorem splice (l r suffix:Tag) :
 restore (xor2 l suffix) l r=xor2 r suffix := by
 rcases l with ⟨a,b⟩;rcases r with ⟨c,d⟩;rcases suffix with ⟨e,f⟩
 simp [restore,xor2];constructor <;> first | (cases a <;> cases c <;> cases e <;> rfl) | (cases b <;> cases d <;> cases f <;> rfl)
theorem twice (l r h:Tag) : restore (restore h l r) l r=h := by
 unfold restore;have aux:∀p q:Tag,xor2 (xor2 p q) q=p:=by intro p q;simp [xor2]
 apply aux
theorem fixedPrice (l r suffix:Int) : (r+suffix)-(l+suffix)=r-l := by omega
theorem shared (a b c d x y:Int) (h:a≤b) (k:c≤d) :
 a+x+c+y≤b+x+d+y := by omega
-- If a two-bit tag is used, one cheapest prefix per color suffices before a fixed suffix.
theorem shortlist {α:Type} (key:α → Tag) (c:α → Int) (k:Tag) (x:α) (g:Int)
 (p:key x=k) (q:∀y,key y=k → c x≤c y) :
 ∀z,key z=key x → c x+g≤c z+g := by
 intro z e
 have w:=q z (e.trans p)
 omega
def cheapest {α:Type} (f:α → Int) (x:α):=∀y,f x≤f y
theorem edgeChoice {α β:Type} (f:α → Int) (g:β → Int) (x:α) (y:β)
 (u:cheapest f x) (v:cheapest g y) :
 ∀r s, f x+g y≤f r+g s := by
 intro r s
 exact Int.add_le_add (u r) (v s)
-- The effective one-step deviation is a minimum of existing regret plus one candidate's relative price.
theorem scanStep (a b t u:Int) :
 min (a+t) (b+u) - (a+t)=min 0 ((b-a)+(u-t)) := by omega
theorem screen (orig best ub x:Int) (h:orig≤x) (p:best+ub≤orig) : best≤x-ub := by omega
theorem cutoff (base fee gain future:Int) (q:gain≤2) (p:2≤fee) :
 base+future≤base+fee+future-gain := by omega
theorem nonadditive (x y d e:Int) :
 (x+y)*(x+y)-x*x-y*y=2*x*y ∧
 (d-e)*(d-e)-d*d=e*e-2*d*e := by constructor <;> grind
end TQ17Frontier
#print axioms TQ17Frontier.splice
#print axioms TQ17Frontier.twice
#print axioms TQ17Frontier.fixedPrice
#print axioms TQ17Frontier.shared
#print axioms TQ17Frontier.shortlist
#print axioms TQ17Frontier.edgeChoice
#print axioms TQ17Frontier.scanStep
#print axioms TQ17Frontier.screen
#print axioms TQ17Frontier.cutoff
#print axioms TQ17Frontier.nonadditive
