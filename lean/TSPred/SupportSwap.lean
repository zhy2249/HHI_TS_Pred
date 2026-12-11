module
public import Std
@[expose] public section
namespace TSPred.SupportSwap

/-- Signed swap. Zero has one preimage, even when both signs of a magnitude
    are legal. The opposite signed value is left alone. -/
def transpose (p x : Int) := if x=0 then p else if x=p then 0 else x

theorem involution (p x : Int) : transpose p (transpose p x)=x := by unfold transpose;grind
theorem identity (x : Int) : transpose 0 x=x := by unfold transpose;grind
theorem legal (lo hi p x : Int) (z : lo≤0 ∧ 0≤hi) (a : lo≤p ∧ p≤hi) (b : lo≤x ∧ x≤hi) :
    lo≤transpose p x ∧ transpose p x≤hi := by unfold transpose;grind

/-- Indices are local to the current scan group. Out-of-prefix indices
    represent a missing causal neighbour. -/
structure Site where
  left : Nat
  above : Nat
  diagonal : Nat
  twiceLeft : Nat
  twiceAbove : Nat
deriving Repr

def nominate (l u d ll uu : Int) : Nat×Int :=
  if l≠0 && l==u then (if d==l then 0 else 1,l)
  else
    let h:=l≠0 && l==ll
    let v:=u≠0 && u==uu
    if h==v then (4,0)
    else if h then (if u==0 then 2 else 3,l)
    else (if l==0 then 2 else 3,u)

def key (xs : List Int) (s : Site) : Nat×Int :=
  let get:=fun n => xs[n]?.getD 0
  nominate (get s.left) (get s.above) (get s.diagonal) (get s.twiceLeft) (get s.twiceAbove)

def pivot (mask : Nat) (h : List Int) (s : Site) :=
  let (i,p):=key h s
  if i<4 && mask.testBit i then p else 0

def encode (mask : Nat) (past : List Int) : List (Site×Int) → List (Site×Int)
  | []=>[]
  | (s,q)::tail => (s,transpose (pivot mask past s) q)::encode mask (past++[q]) tail

def decode (mask : Nat) (past : List Int) : List (Site×Int) → List (Site×Int)
  | []=>[]
  | (s,c)::tail =>
    let q:=transpose (pivot mask past s) c
    (s,q)::decode mask (past++[q]) tail

theorem exact (mask : Nat) (past : List Int) (xs : List (Site×Int)) :
    decode mask past (encode mask past xs)=xs := by
  induction xs generalizing past with
  | nil=>rfl
  | cons p xs ih=>rcases p with ⟨s,q⟩;simp [encode,decode,involution,ih]

theorem no_seed (mask n : Nat) (s : Site) : pivot mask (List.replicate n 0) s=0 := by
  have z (i : Nat) : ((List.replicate n (0:Int))[i]?).getD 0=0 := by
    by_cases h : i<n <;> simp [h]
  simp [pivot,key,z,nominate]

theorem before_first (mask n : Nat) (s : Site) (q : Int) :
    transpose (pivot mask (List.replicate n 0) s) q=q := by simp [no_seed,identity]

theorem zero_group (mask n : Nat) (sites : List Site) :
    encode mask (List.replicate n 0) (sites.map (fun s=>(s,0)))=sites.map (fun s=>(s,0)) := by
  induction sites generalizing n with
  | nil=>rfl
  | cons s xs ih=>
    simp only [List.map_cons,encode,before_first]
    have app : List.replicate n (0:Int)++[0]=List.replicate (n+1) 0 := by rw [List.replicate_succ']
    rw [app,ih]

end TSPred.SupportSwap
