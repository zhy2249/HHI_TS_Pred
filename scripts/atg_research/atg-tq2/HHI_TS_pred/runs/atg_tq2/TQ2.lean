import Std

namespace TQ2
-- Unavoidable range on a finite product. The abstract interval endpoints
-- for each coordinate are attainable independently in this lemma.
def radius (a b m : Int) := max (m-a) (b-m)
theorem midpoint (a b : Int) : radius a b ((a+b)/2) = (b-a+1)/2 := by
  unfold radius
  omega
theorem optimal (a b m : Int) : radius a b ((a+b)/2) ≤ radius a b m := by
  rw [midpoint]
  unfold radius
  omega

theorem width_add (alo ahi blo bhi : Int) :
    ahi+bhi - (alo+blo) = (ahi-alo)+(bhi-blo) := by omega

-- A shifted interval shorter than m contains a fixed residue exactly at
-- its nonnegative residue offset. The prototype uses m = 4.
theorem lift_four (v l u : Int) (lo : l ≤ v) (hi : v ≤ u) (short : u-l < 4) :
    (v-l)%4 = v-l := by omega

-- Spans are invariant under changes of a single shared bias.
theorem common_bias (x y b : Int) : (x-b)-(y-b)=x-y := by omega

-- Equality of the sums on a Cartesian grid forces a constant difference
-- along one factor at fixed values of all other factors.
theorem constant_coordinate (x y f g : Int → Int)
    (h : ∀ i j : Int, x i + y j = f i + g j)
    (i k : Int) : x i - f i = x k - f k := by
  have a := h i 0
  have b := h k 0
  omega

-- Exact identity between arithmetic widths computed from a 15-bit
-- state and from its 9-bit bin number.
theorem row_width (q : Nat) (h : q < 32768) :
    (if q < 16384 then q else 32767-q) / 64 = min (q/64) (511-q/64) := by
  split <;> omega

-- Nominal odds update with zero log-lift returns the original row.
theorem identity (r : Nat) (h : r < 512) :
    512*(2*r+1)/((2*r+1)+(1023-2*r)) = r := by
  have t : 2*r+1+(1023-2*r)=1024 := by omega
  rw [t]
  omega

-- H8 projection, signed rounding of 8 contributions in [-128,128].
theorem h8_bound (v : Int) (l : -1024 ≤ v) (u : v ≤ 1024) :
    -128 ≤ (if v<0 then -((-v+4)/8) else (v+4)/8) ∧
    (if v<0 then -((-v+4)/8) else (v+4)/8) ≤ 128 := by
  split <;> omega

#print axioms midpoint
#print axioms optimal
#print axioms width_add
#print axioms lift_four
#print axioms common_bias
#print axioms constant_coordinate
#print axioms row_width
#print axioms identity
#print axioms h8_bound
end TQ2
