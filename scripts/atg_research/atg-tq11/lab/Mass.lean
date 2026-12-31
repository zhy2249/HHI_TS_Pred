import Std
namespace TQ11Measure
-- Conditional denominators share a radix b. Widths are unnormalised integers.
def unit0 (b p : Int) := (b-p)*b
def unit1 (b p q : Int) := p*(b-q)
def heavy (p q : Int) := p*q

theorem digit_sum (b p q : Int) : unit0 b p+unit1 b p q+heavy p q=b^2 := by
  unfold unit0 unit1 heavy;grind
theorem active_sum (b p q : Int) : unit1 b p q+heavy p q=p*b := by
  unfold unit1 heavy;grind
theorem axes_sum (b p q r : Int) :
  (b-p)*(b-q)+(b-p)*q+p*(b-r)+p*r=b^2 := by grind
theorem seven_sum (b p q u v x y : Int) :
    unit0 b p * unit0 b u + unit0 b p * unit1 b u v + unit0 b p * heavy u v +
    unit1 b p q * unit0 b x + unit1 b p q * unit1 b x y + unit1 b p q * heavy x y +
    heavy p q * b^2=b^4 := by
  unfold unit0 unit1 heavy;grind
theorem discount (b q p : Int) : b*p = (b-q)*p+q*p := by grind
theorem positive (b p q : Int) (hb : b>p) (hp : p>0) (hq : q>0) (hr : q<b) :
   unit0 b p>0 ∧ unit1 b p q>0 ∧ heavy p q>0 := by
  unfold unit0 unit1 heavy
  exact ⟨Int.mul_pos (by omega) (by omega),Int.mul_pos (by omega) (by omega), Int.mul_pos hp hq⟩

-- Every prefix is a half-open interval, lifted once to the next common denominator.
def mid (l w p b : Int) := l*b+w*(b-p)
theorem interval (l w p b : Int) (hw : 0<w) (hp : 0<p) (hb : p<b) :
   l*b < mid l w p b ∧ mid l w p b < (l+w)*b := by
  have x := Int.mul_pos hw hp
  have y := Int.mul_pos hw (show 0 < b-p by omega)
  unfold mid;grind
theorem complement (l w p b : Int) : (l+w)*b-mid l w p b=w*p := by unfold mid;grind
theorem split (l w p b : Int) : mid l w p b-l*b=w*(b-p) := by unfold mid;omega
theorem endpoint (a b c : Int) : (b-a)+(c-b)=c-a := by omega
theorem floor_error (q u v r h : Int) (_pos : q>0)
    (h1 : q*u ≤ r) (h2 : r<q*(u+1)) (h3 : q*v≤h) (h4 : h<q*(v+1)) :
    -q < q*(v-u)-(h-r) ∧ q*(v-u)-(h-r)<q := by
  have e : q*(v-u)=q*v-q*u := by grind
  have a : q*(u+1)=q*u+q := by grind
  have b : q*(v+1)=q*v+q := by grind
  omega
theorem minwidth (q r d : Int) (hq : q>0) (h : r≥q) (t : -q<q*d-r) : 0<d := by
  by_cases h1 : d>0
  · exact h1
  · have := Int.mul_nonneg (show 0≤q by omega) (show 0≤ -d by omega)
    rw [Int.mul_neg] at this
    omega
theorem bound4 : (1024:Nat)^4=2^40 ∧ (1024:Nat)^4*256=2^48 := by decide

-- Variable depth paths and the identity behind the matched-probability control.
def product (l : List Int) := l.foldr (fun x y => x*y) 1
theorem append (a b : List Int) : product (a++b)=product a * product b := by
  induction a with
  | nil => simp [product]
  | cons x xs ih =>
    change x * product (xs ++ b) = (x*product xs)*product b
    rw [ih,Int.mul_assoc]
theorem packets (a b c : List Int) :
    product (a++b)*product c=product a*product (b++c) := by
  rw [append,append,Int.mul_assoc]
theorem answer_charge (u v k t : Int) (h : u*v=k*t) : u*v-k*t=0 := by omega
theorem preserve_label (r : Nat) (h : r<512) :
    0 < 2*r+1 ∧ 2*r+1<1024 ∧ 1023-2*r>0 ∧ (2*r+1)+(1023-2*r)=1024 := by omega
theorem ramp (r : Int) (h : 0≤r) (e : r≤511) :
    0≤ (2*r+1)*(1023-2*r) ∧ (2*r+1)*(1023-2*r)≤262144 := by
  have q := Int.mul_nonneg (show 0≤2*r+1 by omega) (show 0≤1023-2*r by omega)
  have z : 0≤(2*r-511)*(2*r-511) := by
    by_cases a : 0≤2*r-511
    · exact Int.mul_nonneg a a
    · have n : 0 ≤ -(2*r-511) := by omega
      have b := Int.mul_nonneg n n
      rw [Int.neg_mul, Int.mul_neg, Int.neg_neg] at b
      exact b
  grind
end TQ11Measure
#print axioms TQ11Measure.digit_sum
#print axioms TQ11Measure.active_sum
#print axioms TQ11Measure.axes_sum
#print axioms TQ11Measure.seven_sum
#print axioms TQ11Measure.discount
#print axioms TQ11Measure.positive
#print axioms TQ11Measure.interval
#print axioms TQ11Measure.complement
#print axioms TQ11Measure.split
#print axioms TQ11Measure.endpoint
#print axioms TQ11Measure.floor_error
#print axioms TQ11Measure.minwidth
#print axioms TQ11Measure.bound4
#print axioms TQ11Measure.append
#print axioms TQ11Measure.packets
#print axioms TQ11Measure.answer_charge
#print axioms TQ11Measure.preserve_label
#print axioms TQ11Measure.ramp
