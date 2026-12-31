import Std
namespace TQ17Slack
structure Edge where
 before : Int
 after : Int
 fee : Int
 labelBefore : Bool
 labelAfter : Bool
 change : Bool
def toll (e:Edge):= e.before+e.fee-e.after
def color (e:Edge):= e.labelBefore ^^ e.change ^^ e.labelAfter
def cost : List Edge → Int
 | []=>0
 | e::s=>e.fee+cost s
def gap : List Edge → Int
 | []=>0
 | e::s=>toll e+gap s
def tag : List Edge → Bool
 | [] => false
 | e::s => e.change ^^ tag s
def residue : List Edge → Bool
 | [] => false
 | e::s => color e ^^ residue s
-- Prefix potentials may coincide. The chosen minimizing tree is deterministic.
def valid (x:Int) (a:Bool) (y:Int) (b:Bool) : List Edge → Prop
 | []=>x=y ∧ a=b
 | e::s=>e.before=x ∧ e.labelBefore=a ∧ 0≤toll e ∧ valid e.after e.labelAfter y b s
theorem telescope (s:List Edge) (x y:Int) (a b:Bool) (h:valid x a y b s) :
 gap s=x+cost s-y ∧ residue s=(a ^^ tag s ^^ b) ∧ 0≤gap s := by
 induction s generalizing x a with
 | nil =>
   simp [valid] at h
   obtain ⟨r,p⟩:=h
   simp [r,p,gap,cost,residue,tag]
 | cons e s ih =>
   obtain ⟨k,m,l,p⟩:=h
   obtain ⟨u,v,w⟩:=ih e.after e.labelAfter p
   refine ⟨?_,?_,?_⟩
   · simp only [gap,toll,cost];omega
   · simp [residue,tag,color,v,m]
   · rw [gap];omega
theorem zeroPrefix (e:Edge) (s:List Edge) (a:color e=false) :
 residue (e::s)=residue s := by simp [residue,a]
theorem addGap (e:Edge) (s:List Edge) (g:gap s=0) : gap (e::s)=toll e := by simp [gap,g]
theorem lower (s:List Edge) (x y:Int) (a b:Bool) (h:valid x a y b s) : y≤x+cost s := by
 have t:=telescope s x y a b h;omega
theorem positiveEdge (s:List Edge) (u:residue s=true) :
 ∃e∈s,color e=true := by
 induction s with
 | nil => simp [residue] at u
 | cons e s ih =>
   cases k:color e with
   | true => exact ⟨e,by simp,k⟩
   | false =>
     simp [residue,k] at u
     obtain ⟨b,c,d⟩:=ih u
     exact ⟨b,by simp [c],d⟩
-- Minimum target can be certified by one edge between unconstrained optimal prefix and suffix for a binary tag.
structure Point where
 front : Bool
 back : Bool
def opposite (x:Point) := x.front ^^ x.back
def gives (u v:Point) (edge:Bool) := u.front ^^ edge ^^ v.back
def covers (start:Point) (wanted:Bool) : List (Bool × Point) → Prop
 | []=>opposite start=wanted
 | (z,p)::xs=>opposite start=wanted ∨ gives start p z=wanted ∨ covers p wanted xs
theorem distinct (a x y b:Bool) (e:(x ^^ b)≠a) (j:(y ^^ b)≠a) : x=y := by
 cases a <;> cases x <;> cases y <;> cases b <;> simp_all
-- relative to a suffix of an actual path, include its own terminal back value
def total : List (Bool × Point) → Bool
 | []=>false
 | (z,_)::xs=>z ^^ total xs
def lastPt (u:Point) : List (Bool × Point) → Point
 | [] => u
 | (_,p)::xs => lastPt p xs
theorem bridge (xs:List (Bool × Point)) (u:Point) (a:Bool)
 (h:(u.front ^^ total xs ^^ (lastPt u xs).back)=a) : covers u a xs := by
 induction xs generalizing u with
 | nil => simpa [covers,total,lastPt,opposite] using h
 | cons x xs ih =>
   rcases x with ⟨z,p⟩
   rw [covers]
   by_cases w:opposite u=a
   · exact Or.inl w
   by_cases e:gives u p z=a
   · exact Or.inr (Or.inl e)
   right;right
   by_cases j:opposite p=a
   · cases xs <;> simp [covers,j]
   apply ih p
   simp only [lastPt,total] at h
   unfold gives at e
   unfold opposite at j
   have eq:=distinct a (u.front ^^ z) p.front p.back e j
   rw [←eq]
   simpa using h
theorem physical (a b c d r s:Int) (h:a≤b) (k:c≤d) (p:r=s) :
 a+r+c≤b+s+d := by omega
theorem band (x y z limit:Int) (h:0≤x) (k:0≤y) (p:x>limit) :
 x+y+z>limit+z ∧ z≤x+z := by omega
end TQ17Slack
#print axioms TQ17Slack.telescope
#print axioms TQ17Slack.zeroPrefix
#print axioms TQ17Slack.addGap
#print axioms TQ17Slack.lower
#print axioms TQ17Slack.positiveEdge
#print axioms TQ17Slack.distinct
#print axioms TQ17Slack.bridge
#print axioms TQ17Slack.physical
#print axioms TQ17Slack.band
