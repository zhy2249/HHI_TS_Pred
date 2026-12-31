import Std
namespace TQ12Register

-- Each element of a list is the xor of the visible column masks through one receiving block.
def observe (r : Nat) : List Nat → List Bool
 | [] => []
 | a::xs => Nat.testBit (r ^^^ a) 0 :: observe ((r ^^^ a)/2) xs
def legal (r : Nat) : List Nat → List Bool → Prop
 | [],[] => True
 | a::xs,y::ys => Nat.testBit (r ^^^ a) 0=y ∧ legal ((r ^^^ a)/2) xs ys
 | _,_ => False

theorem exact_readout (r : Nat) (xs : List Nat) (ys : List Bool) :
   legal r xs ys ↔ observe r xs=ys := by
 induction xs generalizing r ys with
 | nil => cases ys <;> simp [observe,legal]
 | cons a xs ih => cases ys <;> simp [observe,legal,ih]
theorem uniqueness (r : Nat) (xs : List Nat) (a b : List Bool)
   (ha : legal r xs a) (hb : legal r xs b) : a=b :=
 ((exact_readout r xs a).mp ha).symm.trans ((exact_readout r xs b).mp hb)
theorem count (r : Nat) (xs : List Nat) : (observe r xs).length=xs.length := by
 induction xs generalizing r with
 | nil => rfl
 | cons x xs h => simp [observe,h]
theorem causal (r : Nat) (xs ys : List Nat) :
   (observe r (xs++ys)).take xs.length=observe r xs := by
 induction xs generalizing r with
 | nil => simp [observe]
 | cons a xs ih => simp [observe,ih]

def mix (r : Nat) (xs : List Nat) := xs.foldl Nat.xor r
theorem split (r : Nat) (xs ys : List Nat) :
    mix r (xs++ys)=mix (mix r xs) ys := by simp [mix]
theorem compact (r : Nat) (xs : List Nat) :
   mix r xs=r ^^^ mix 0 xs := by
 induction xs generalizing r with
 | nil => simp [mix]
 | cons a xs ih =>
   change mix (r ^^^ a) xs = r ^^^ mix (0 ^^^ a) xs
   rw [ih,Nat.zero_xor,ih a,Nat.xor_assoc]
theorem mix_bound {r w : Nat} (xs : List Nat) (hr : r<2^w)
   (h : ∀ a ∈ xs, a<2^w) : mix r xs<2^w := by
 induction xs generalizing r with
 | nil => exact hr
 | cons x xs ih =>
   change mix (r ^^^ x) xs < 2^w
   exact ih (Nat.xor_lt_two_pow hr (h x (by simp))) (fun a ha => h a (by simp [ha]))
theorem shift_bound {r x w : Nat} (hr:r<2^w) (hx:x<2^w) :
   (r ^^^ x)/2<2^w := by
 have q:=Nat.xor_lt_two_pow hr hx
 omega

-- Exact diagonal identity for any number of future outputs.
def diagonal (xs : List Nat) (k : Nat) : Bool :=
 match xs,k with
 | [],_ => false
 | a::_,0 => a.testBit 0
 | a::ys,j+1 => (a.testBit (j+1) ^^ diagonal ys j)
theorem diagonal_formula (xs : List Nat) (r k : Nat) (h:k<xs.length) :
   (observe r xs)[k]?=some (r.testBit k ^^ diagonal xs k) := by
 induction xs generalizing r k with
 | nil => simp at h
 | cons a xs ih =>
   cases k with
   | zero => rw [observe,List.getElem?_cons_zero,diagonal,Nat.testBit_xor]
   | succ j =>
     simp only [List.length_cons,Nat.succ_lt_succ_iff] at h
     rw [observe,List.getElem?_cons_succ,ih _ _ h,Nat.testBit_div_two,Nat.testBit_xor,
          Bool.xor_assoc,diagonal]

-- Indistinguishability under W zero future inputs forces equal states.
def digits (w r : Nat) := observe r (List.replicate w 0)
theorem next_digit (w r : Nat) :
   digits (w+1) r = r.testBit 0 :: digits w (r/2) := by
   simp [digits,List.replicate_succ,observe]
theorem distinguish {w r t : Nat} (hr:r<2^w) (ht:t<2^w)
   (h:digits w r=digits w t) : r=t := by
 induction w generalizing r t with
 | zero => simp at hr ht;omega
 | succ w ih =>
   rw [next_digit,next_digit,List.cons.injEq] at h
   rw [Nat.pow_succ] at hr ht
   have e:=ih (r:=r/2) (t:=t/2) (by omega) (by omega) h.2
   have d:=h.1
   simp [Nat.testBit_zero] at d
   omega
theorem no_merge {A : Type} {w : Nat} (tag : Nat → A) (read : A → List Bool)
   (exactly : ∀ x<2^w, read (tag x)=digits w x)
   {x y : Nat} (u:x<2^w) (v:y<2^w) (same:tag x=tag y) : x=y := by
   apply distinguish u v
   rw [← exactly x u,← exactly y v,same]
theorem same_reply_next (x y : Nat) (h:x%2=y%2) (g:x/2=y/2) : x=y := by omega
theorem forget (x y : Nat) (h:x/2=y/2) (us : List Nat) :
   observe (x/2) us=observe (y/2) us := by rw [h]
theorem worked : observe 0 [5,1,6]=[true,true,true] := by decide
end TQ12Register
#print axioms TQ12Register.exact_readout
#print axioms TQ12Register.uniqueness
#print axioms TQ12Register.count
#print axioms TQ12Register.causal
#print axioms TQ12Register.split
#print axioms TQ12Register.compact
#print axioms TQ12Register.mix_bound
#print axioms TQ12Register.shift_bound
#print axioms TQ12Register.diagonal_formula
#print axioms TQ12Register.next_digit
#print axioms TQ12Register.distinguish
#print axioms TQ12Register.no_merge
#print axioms TQ12Register.same_reply_next
#print axioms TQ12Register.forget
#print axioms TQ12Register.worked
