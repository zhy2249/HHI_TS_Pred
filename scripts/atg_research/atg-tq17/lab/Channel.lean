import Std
namespace TQ17Channel
def best {α:Type} (c:α → Int) (q:α) := ∀p,c q≤c p
def viable {α:Type} (f:α → Int) (h:α → Bool) (x:α) := h x=true ∧ ∀y,h y=true → f x≤f y
-- C is old total price including explicit index. r is the saving for each legal word.
theorem exactDebit {α:Type} (C r:α → Int) (h:α → Bool) (x y:α) (p:best C x)
 (_q:viable (fun t=>C t-r t) h y) :
 C x-(C y-r y)= r y-(C y-C x) ∧ 0≤C y-C x := by
 have s:=p y;omega
theorem breakEven {α:Type} (C r:α → Int) (h:α → Bool) (x y:α)
 (q:viable (fun t=>C t-r t) h y) :
 C y-r y<C x ↔ ∃p,h p=true ∧ C p-C x<r p := by
 constructor
 · intro e;exact ⟨y,q.1,by omega⟩
 · rintro ⟨p,m,k⟩
   have l:C y-r y≤C p-r p:=q.2 p m
   omega
theorem lucky {α:Type} (C r:α → Int) (h:α → Bool) (x y:α)
 (p:best C x) (q:viable (fun t=>C t-r t) h y) (m:h x=true)
 (u:∀t, r t≤r x) : C x-(C y-r y)=r x := by
 have j:C y-r y≤C x-r x:=q.2 x m
 have k:=p y;have l:=u y;omega
theorem cannotWin {α:Type} (C r:α → Int) (h:α → Bool) (y:α)
 (q:viable (fun t=>C t-r t) h y) (B:Int)
 (u:∀t,h t=true → B+r t≤C t) : B≤C y-r y := by
 have v:=u y q.1;omega
theorem bound {α:Type} (C r:α → Int) (x y:α) (n:Int)
 (p:best C x) (u:r y≤n) : C x-(C y-r y)≤n := by have q:=p y;omega
theorem partialBound {α:Type} (C:α → Int) (sure trueSet possible:α → Bool)
 (x y z:α) (hs:viable C sure x) (ht:viable C trueSet y) (hp:viable C possible z)
 (a:∀t,sure t=true → trueSet t=true) (b:∀t,trueSet t=true → possible t=true) :
 C z≤C y ∧ C y≤C x := by
 exact ⟨hp.2 y (b y ht.1),ht.2 x (a x hs.1)⟩
theorem poolBias (a b c:Int) : a-c=(a-b)+(b-c) := by omega
theorem independent (a b c d:Int) : (a-d)-(a-b)-(a-c)=(c-d)-(a-b) := by omega
theorem cross (a b c d:Int) : (c-d)-(a-b)=(b-d)-(a-c) := by omega
theorem countOnce (a b c d:Int) :
 a-d=(a-b)+(a-c)+((c-d)-(a-b)) := by omega
theorem recovered (a b:Int) (u:a≤b) : max 0 (2-(b-a))≤2 := by omega
theorem splitGain (d e:Int) : d=e+max 0 (d-e)-max 0 (e-d) := by omega
end TQ17Channel
#print axioms TQ17Channel.exactDebit
#print axioms TQ17Channel.breakEven
#print axioms TQ17Channel.lucky
#print axioms TQ17Channel.cannotWin
#print axioms TQ17Channel.bound
#print axioms TQ17Channel.partialBound
#print axioms TQ17Channel.poolBias
#print axioms TQ17Channel.independent
#print axioms TQ17Channel.cross
#print axioms TQ17Channel.countOnce
#print axioms TQ17Channel.recovered
#print axioms TQ17Channel.splitGain
