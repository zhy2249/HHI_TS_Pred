import Std
namespace TQ14Solver
-- N is an arbitrary candidate type, P states which representatives are permitted.
def AtMin {N:Type} (f:N→Int) (P:N→Prop) (x:N) := P x ∧ ∀y,P y→f x≤f y
theorem product {A B:Type} (f:A→Int) (g:B→Int) (p:A→Prop) (q:B→Prop)
 (x:A) (y:B) (u:AtMin f p x) (v:AtMin g q y) :
 AtMin (fun t:A×B=>f t.1+g t.2) (fun t=>p t.1 ∧ q t.2) (x,y) := by
 constructor
 · exact ⟨u.1,v.1⟩
 · rintro ⟨a,b⟩ ⟨h,k⟩
   exact Int.add_le_add (u.2 a h) (v.2 b k)
theorem partition {A G:Type} (f:A→Int) (p:A→Prop) (label:A→G) (win:G→A)
 (valid:G→Prop) (cover:∀x,p x→valid (label x))
 (g:G) (localMin:∀k,valid k→AtMin f (fun x=>p x ∧ label x=k) (win k))
 (w:AtMin (fun k=>f (win k)) valid g) : AtMin f p (win g) := by
 refine ⟨(localMin g w.1).1.1,?_⟩
 intro x h
 have k:=cover x h
 exact Int.le_trans (w.2 (label x) k) ((localMin (label x) k).2 x ⟨h,rfl⟩)
theorem replace (a b tail:Int) (w:a≤b) : a+tail≤b+tail := by omega
theorem stable_bound (a b u v e:Int) (gap:b-a≥e) (h:u-v≤e) : a+u≤b+v := by omega
theorem conflict : (0:Int)<1 ∧ 0+2>1+0 := by decide

def sq (a:Int) := a*a
def cost (x u w r:Int) := w*sq (x-u)+r
theorem decideLevel (x u v w ru rv:Int) :
 cost x u w ru - cost x v w rv = w*(v-u)*(2*x-u-v)+ru-rv := by
 unfold cost sq;grind
theorem compare (x u v w ru rv:Int) :
 cost x v w rv≤cost x u w ru ↔ rv-ru≤w*(v-u)*(2*x-u-v) := by
 have g:=decideLevel x u v w ru rv;omega
theorem shift (a b e:Int) : sq (e-a)-sq (e-b)=(b-a)*(2*e-a-b) := by unfold sq;grind
theorem signChoice (x y c d:Int) :
 min (sq (x-c)+sq (y-d)) (sq (x+c)+sq (y+d)) =
 sq x+sq y+sq c+sq d-2*max (x*c+y*d) (-(x*c+y*d)) := by
 have p:sq (x-c)+sq (y-d)=sq x+sq y+sq c+sq d-2*(x*c+y*d):=by unfold sq;grind
 have q:sq (x+c)+sq (y+d)=sq x+sq y+sq c+sq d+2*(x*c+y*d):=by unfold sq;grind
 rw[p,q];omega
theorem same_price_does_not_change (u v r:Int) : min (u+r) (v+r)=min u v+r := by omega

-- Independent lower and upper prices for the winning path and every competitor.
theorem distance (d e k:Int) (h:0≤d) (u: -k≤e) (v:e≤k) :
  max 0 (d-k) ≤ max (d+e) (-(d+e)) ∧ max (d+e) (-(d+e)) ≤ d+k := by omega
theorem squared (a b:Int) (h:0≤a) (q:a≤b) : sq a≤sq b := by
 have y:=Int.mul_nonneg (show 0≤b-a by omega) (show 0≤b+a by omega)
 unfold sq;grind
theorem skip (u lo now rival:Int) (old:now≤u) (others:lo≤rival) (test:u≤lo) :
 now≤rival := by omega
theorem supportRoom (keep best u lo:Int) (p:keep≤u) (q:lo≤best) :
 keep-min keep best≤max 0 (u-lo) := by omega
theorem labelRoom (a best lo:Int) (q:lo≤best) :
 max 0 (a-best)≤max 0 (a-lo) := by omega
theorem split_cost (a b c:Int) : a-c=(a-b)+(b-c) := by omega
theorem nonnegative (a b c:Int) (h:c≤b) : a-c≥a-b := by omega
theorem penalty (a b c d:Int) (h:0≤d) (r:c≤b) :
  min a (b+d) ≥ min a c := by omega
end TQ14Solver
#print axioms TQ14Solver.product
#print axioms TQ14Solver.partition
#print axioms TQ14Solver.replace
#print axioms TQ14Solver.stable_bound
#print axioms TQ14Solver.conflict
#print axioms TQ14Solver.decideLevel
#print axioms TQ14Solver.compare
#print axioms TQ14Solver.shift
#print axioms TQ14Solver.signChoice
#print axioms TQ14Solver.same_price_does_not_change
#print axioms TQ14Solver.distance
#print axioms TQ14Solver.squared
#print axioms TQ14Solver.skip
#print axioms TQ14Solver.supportRoom
#print axioms TQ14Solver.labelRoom
#print axioms TQ14Solver.split_cost
#print axioms TQ14Solver.nonnegative
#print axioms TQ14Solver.penalty
