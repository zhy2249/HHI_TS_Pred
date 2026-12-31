import Std
namespace TQ13Synthesis
def mag (m a:Nat) := if m=0 then 0 else 2*m-a
def shrink (g x : Nat) := (g*x+4)/8
def round8 (x:Nat) := (x+4)/8
theorem no_zero (m a:Nat) (h:m>0) (p:a<2) : 0<mag m a := by unfold mag;split<;>omega
theorem mag_inverse (m a:Nat) (p:a<2) : (mag m a+1)/2=m := by unfold mag;split<;>omega
theorem raw (x:Nat) : shrink 8 x=x := by unfold shrink;omega
theorem noCalc (g:Nat) : shrink g 0=0 := by unfold shrink;simp
theorem active (g x:Nat) (p:g=6 ∨ g=7 ∨ g=8) (h:x>0) : shrink g x>0 := by
 unfold shrink;rcases p with rfl|rfl|rfl <;>omega
theorem contraction (g x:Nat) (p:g=6 ∨ g=7 ∨ g=8) : shrink g x≤x := by
 unfold shrink;rcases p with rfl|rfl|rfl <;>omega
theorem distinct (x:Nat) (e:x≥8) : shrink 6 x<shrink 7 x ∧ shrink 7 x<x := by
 unfold shrink;omega
theorem error (g x:Nat) : 8*shrink g x≤g*x+4 ∧ g*x≤8*shrink g x+3 := by unfold shrink;omega
theorem ordered (x y g:Nat) (e:x≤y) : shrink g x ≤ shrink g y := by
 have k:=Nat.mul_le_mul_left g e;unfold shrink;omega
theorem width (x:Nat) (h:x≤32768) (a:Nat) (v:a≤8) : a*x+4<2^19 := by
 have g:=Nat.mul_le_mul_right x v;omega
theorem sameAxis (x:Nat) : shrink 7 x=(8*x-x+4)/8 ∧ shrink 6 x=(8*x-2*x+4)/8 := by
 unfold shrink;omega

-- Guarded accessory choice at the end of a TU. No access to any other TU.
inductive Action | off | wide | tight deriving DecidableEq
open Action
def menu (L:Nat) (a b c:Bool) :=
 if L<32 || (b && !c) then off else if a then tight else wide
def gains : Action → Bool → Nat
 | off,_ => 8
 | wide,false => 8
 | tight,false => 8
 | wide,true => 7
 | tight,true => 6
def fee : Action → Nat
 | off => 0
 | _ => 1
def valid (u:Action) (y:Bool) := u≠off ∨ y=false
theorem gate_early (L:Nat) (t:L<32) (a b c:Bool) : menu L a b c=off := by simp [menu,t]
theorem neutral (u:Action) : gains u false=8 := by cases u <;> rfl
theorem admissible (u:Action) : valid u false := by exact Or.inr rfl
theorem length (u:Action) : fee u≤1 := by cases u <;>decide
theorem decode (u:Action) (v w:Bool) (h:valid u v) (k:valid u w) (e:gains u v=gains u w) : v=w := by
 cases u<;>cases v<;>cases w<;>simp_all [valid,gains]
theorem fee_charged (u:Action) (v:Bool) (h:gains u v≠8) : fee u=1 := by
 cases u <;>simp_all [gains,fee]
theorem inconsistent : menu 38 false true false=off ∧ menu 38 false true true=wide := by decide
theorem guardChange : menu 31 true false false=off ∧ menu 32 true false false=tight := by decide
theorem numeric : shrink 7 60=53 ∧ shrink 6 60=45 := by decide
end TQ13Synthesis
#print axioms TQ13Synthesis.no_zero
#print axioms TQ13Synthesis.mag_inverse
#print axioms TQ13Synthesis.raw
#print axioms TQ13Synthesis.noCalc
#print axioms TQ13Synthesis.active
#print axioms TQ13Synthesis.contraction
#print axioms TQ13Synthesis.distinct
#print axioms TQ13Synthesis.error
#print axioms TQ13Synthesis.ordered
#print axioms TQ13Synthesis.width
#print axioms TQ13Synthesis.sameAxis
#print axioms TQ13Synthesis.gate_early
#print axioms TQ13Synthesis.neutral
#print axioms TQ13Synthesis.admissible
#print axioms TQ13Synthesis.length
#print axioms TQ13Synthesis.decode
#print axioms TQ13Synthesis.fee_charged
#print axioms TQ13Synthesis.inconsistent
#print axioms TQ13Synthesis.guardChange
#print axioms TQ13Synthesis.numeric
