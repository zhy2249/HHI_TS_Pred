import Std
namespace TQ15Rectangle
def signed (b:Bool) (x:Int) := if b then -x else x
theorem triple (x y z:Int) (a b c d:Bool) :
 signed (a ^^ d) x * signed (b ^^ d) y * signed (b ^^ c) z =
 signed (a ^^ c) (x*y*z) := by
 cases a <;> cases b <;> cases c <;> cases d <;> simp [signed] <;> grind
theorem signedSum (b:Bool) (l:List Int) :
 (l.map (signed b)).sum = signed b l.sum := by
 induction l with
 | nil => simp [signed]
 | cons x xs ih =>
   rw [List.map_cons,List.sum_cons,List.sum_cons,ih]
   unfold signed; split <;> omega
theorem forced (x:Int) (h:signed true x=x) : x=0 := by
 simp [signed] at h;omega
theorem disconnection {α:Type} (obs:α) (act:α → α) (eval:α → Int)
 (a:act obs=obs) (e:eval (act obs)= -eval obs) : eval obs=0 := by
 rw [a] at e; omega
theorem shortPath (n:Nat) (odd:n%2=1) (missing:n≠1) : 3≤n := by omega
theorem count (n:Nat) (s:Int) (h:-↑n≤s) (u:s≤↑n) (k:n≤7*7) : -49≤s ∧ s≤49 := by omega
theorem rowDot (same diff:Int) : same+diff-2*diff=same-diff := by omega
def delta (g:Nat) (p:Int) : Int :=
 signed (decide (p<0)) (Int.ofNat ((g * min 32 p.natAbs +64)/128))
theorem oddRound (g:Nat) (p:Int) : delta g (-p)= -delta g p := by
 by_cases k:p=0
 · simp [delta,k,signed]
 · have u:(-p).natAbs=p.natAbs:=Int.natAbs_neg p
   unfold delta;rw [u]
   simp only [signed,decide_eq_true_eq]
   split <;> split <;> omega
theorem example3 : delta 24 ((-1)*1*(-1))=0 ∧ delta 24 4=1 ∧ delta 24 (-4)= -1 := by decide
end TQ15Rectangle
#print axioms TQ15Rectangle.triple
#print axioms TQ15Rectangle.signedSum
#print axioms TQ15Rectangle.forced
#print axioms TQ15Rectangle.disconnection
#print axioms TQ15Rectangle.shortPath
#print axioms TQ15Rectangle.count
#print axioms TQ15Rectangle.rowDot
#print axioms TQ15Rectangle.oddRound
#print axioms TQ15Rectangle.example3
