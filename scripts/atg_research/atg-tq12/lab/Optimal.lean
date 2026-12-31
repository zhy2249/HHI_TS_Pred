import Std
namespace TQ12Optimal
-- Arbitrary fixed prices in a common unit. Backward Bellman identity on a finite list.
structure Act where
  mask : Nat
  toll : Int
structure Step where
  choices : List Act
  need : Option Bool

def allow (s : Nat) (q : Act) (u : Step) :=
   match u.need with
   | none => True
   | some v => (s ^^^ q.mask).testBit 0=v
def after (s : Nat) (q : Act) (u : Step) :=
   if u.need.isSome then (s ^^^ q.mask)/2 else s ^^^ q.mask

inductive Path : Nat → List Step → Int → Prop where
 | stop (r : Nat) : Path r [] 0
 | go {r : Nat} {t : Step} {ts : List Step} {v : Int} (q : Act) (h : q ∈ t.choices)
    (ok : allow r q t) (rest : Path (after r q t) ts v) : Path r (t::ts) (q.toll+v)

def push (x : Option Int) (f : Int) := x.map (fun v => f+v)
def lower : Option Int → Option Int → Option Int
 | none,t => t
 | s,none => s
 | some s,some t => some (min s t)
def atMost (u : Option Int) (n : Int) := ∃ z, u=some z ∧ z≤n
theorem lower_iff (x y : Option Int) (n : Int) :
  atMost (lower x y) n ↔ atMost x n ∨ atMost y n := by
  cases x <;> cases y <;>simp [atMost,lower] <;> omega
theorem toll_iff (x : Option Int) (f n : Int) :
  atMost (push x f) n ↔ atMost x (n-f) := by
  cases x <;> simp [atMost,push] <;>omega
theorem minimum {A : Type} (ls : List A) (f : A → Option Int) (n : Int) :
  atMost ((ls.map f).foldr lower none) n ↔ ∃ q∈ls, atMost (f q) n := by
  induction ls with
  | nil => simp [atMost]
  | cons x xs h => simp only [List.map_cons,List.foldr_cons,lower_iff,h,List.mem_cons];grind

instance (s:Nat) (q:Act) (t:Step) : Decidable (allow s q t) := by
 unfold allow
 cases t.need <;> simp only <;>infer_instance

def optimum (s : Nat) : List Step → Option Int
 | [] => some 0
 | t::ts => (t.choices.map (fun q => if allow s q t then
           push (optimum (after s q t) ts) q.toll else none)).foldr lower none

theorem bellman (s : Nat) (ts : List Step) (n : Int) :
   atMost (optimum s ts) n ↔ ∃ z, Path s ts z ∧ z≤n := by
 induction ts generalizing s n with
 | nil =>
   constructor
   · intro h;exact ⟨0,Path.stop s,by simpa [optimum,atMost] using h⟩
   · rintro ⟨v,h,j⟩;cases h;exact ⟨0,rfl,j⟩
 | cons t ts ih =>
   rw [optimum,minimum]
   constructor
   · rintro ⟨q,h,b⟩
     by_cases ok : allow s q t
     · rw [ite_eq_left ok,toll_iff,ih] at b
       obtain ⟨v,rest,e⟩:=b
       exact ⟨_,.go q h ok rest,by omega⟩
     · simp [ok,atMost] at b
   · rintro ⟨v,g,e⟩
     cases g with
     | @go _ _ _ j q h ok rest =>
       refine ⟨q,h,?_⟩
       simp only [ite_eq_left ok,toll_iff,ih]
       exact ⟨j,rest,by omega⟩

theorem optimum_none (s:Nat) (ts:List Step) :
    optimum s ts=none ↔ ∀ z, ¬ Path s ts z := by
 constructor
 · intro h z p
   have g:=(bellman s ts z).mpr ⟨z,p,by omega⟩
   simp [h,atMost] at g
 · intro h
   cases u:optimum s ts with
   | none => rfl
   | some v =>
     obtain ⟨z,w,_⟩:=(bellman s ts v).mp ⟨v,u,by omega⟩
     exact False.elim (h z w)
theorem optimum_attained {s:Nat} {ts:List Step} {v:Int} (e:optimum s ts=some v) :
   Path s ts v ∧ ∀ z, Path s ts z → v≤z := by
 have low : ∀ z, Path s ts z → v≤z := by
   intro z h
   have x:=(bellman s ts z).mpr ⟨z,h,by omega⟩
   simpa [atMost,e] using x
 obtain ⟨z,h,k⟩:=(bellman s ts v).mp ⟨v,e,by omega⟩
 have b:=low z h
 rw [show v=z by omega]
 exact ⟨h,by rw [show z=v by omega];exact low⟩
theorem dominant (x y v : Int) (h : x≤y) : x+v≤y+v := by omega
theorem exchange (s : Nat) (t : Step) (a b : Act) (h:a.mask=b.mask) :
  allow s a t=allow s b t ∧ after s a t=after s b t := by unfold allow after;rw [h];simp
theorem role_bound (v w e : Int) (_h:w≥v) : w-v + (e-w)=e-v := by omega
theorem all_or_off (b c f:Int) : max 0 (b-c)-f=b-min b c-f := by omega
theorem restricted_bound (v x y:Int) (h:x≤y) : v-y≤v-x := by omega
theorem dominance_fails : (0:Int)<1 ∧ 0+3>1+0 := by decide
end TQ12Optimal
#print axioms TQ12Optimal.lower_iff
#print axioms TQ12Optimal.toll_iff
#print axioms TQ12Optimal.minimum
#print axioms TQ12Optimal.bellman
#print axioms TQ12Optimal.optimum_none
#print axioms TQ12Optimal.optimum_attained
#print axioms TQ12Optimal.dominant
#print axioms TQ12Optimal.exchange
#print axioms TQ12Optimal.role_bound
#print axioms TQ12Optimal.all_or_off
#print axioms TQ12Optimal.restricted_bound
#print axioms TQ12Optimal.dominance_fails
