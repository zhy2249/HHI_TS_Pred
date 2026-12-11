module
public import TSPred.AmplitudeCentroid
/-! R32 estimates the unobserved block common-mode residual from an affine-null
    boundary measurement. Compute all choices from a snapshot, then apply one
    simultaneous integer step. Includes exact clipping on all four samples. -/
@[expose] public section
namespace TSPred.BoundaryDC
open TSPred.AmplitudeCentroid

def jump (l1 l0 r0 r1 : Int) := 3*l0-l1-3*r0+r1

theorem affine_null (a slope : Int) : jump (a-slope) a (a+slope) (a+2*slope)=0 := by
  unfold jump;grind

theorem relative_dc (l1 l0 r0 r1 a b : Int) :
    jump (l1+a) (l0+a) (r0+b) (r1+b) = jump l1 l0 r0 r1 + 2*(a-b) := by
  unfold jump;grind

def displacement (lo hi x s : Int) := clamp lo hi (x+s)-x

/-- The two doubled single-block proposals bracket the simultaneous edge by
    an exact midpoint, even when the clipped displacement is not constant. -/
theorem edge_midpoint (j a b c d : Int) :
    2*(j+3*b-a-3*c+d) = (j+6*b-2*a)+(j-6*c+2*d) := by omega

theorem edge_contract (j a b c d : Int) :
    2*(j+3*b-a-3*c+d).natAbs ≤ (j+6*b-2*a).natAbs+(j-6*c+2*d).natAbs := by
  have sub:=Int.natAbs_add_le (j+6*b-2*a) (j-6*c+2*d)
  rw [←edge_midpoint j a b c d, Int.natAbs_mul] at sub
  exact sub

structure Edge where
  j : Int
  a : Int
  b : Int
  c : Int
  d : Int

def old (e : Edge) := e.j.natAbs
def actual (e : Edge) := (e.j+3*e.b-e.a-3*e.c+e.d).natAbs
def left (e : Edge) := (e.j+6*e.b-2*e.a).natAbs
def right (e : Edge) := (e.j-6*e.c+2*e.d).natAbs

theorem aggregate (xs : List Edge) :
    2*(xs.map actual).sum ≤ (xs.map left).sum+(xs.map right).sum := by
  induction xs with
  | nil => simp
  | cons e xs ih =>
    have bound := edge_contract e.j e.a e.b e.c e.d
    simp only [List.map_cons,List.sum_cons]
    unfold actual left right at *
    omega

/-- The premise is the sum of actual independent block scores, checked after
    each block selects among its three moves. Restricting any block to the zero
    move remains legal. The resulting whole-picture edge score cannot increase. -/
theorem simultaneous (xs : List Edge)
    (individual : (xs.map left).sum+(xs.map right).sum ≤ 2*(xs.map old).sum) :
    (xs.map actual).sum ≤ (xs.map old).sum := by
  have := aggregate xs;omega

/-- A block's score uses zero as an available action. This is how the actual
    optimizer discharges the independent-score condition, with native tie rules. -/
theorem chosen_nonpositive (m p : Int) :
    value m p (winner m p) ≤ 0 := by simpa [value] using minimum m p 0

end TSPred.BoundaryDC
