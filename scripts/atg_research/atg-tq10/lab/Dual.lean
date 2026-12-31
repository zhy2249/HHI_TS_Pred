import Std
namespace TQ10Dual

def val (z p : Int) := max 0 (z-p)
theorem each (x y z w p : Int) :
    max (max x y) (max z w) ≤ p+val x p+val y p+val z p+val w p := by
  unfold val; omega

structure Row where
  p : Int
  x : Int
  y : Int
  z : Int
  w : Int

def pre (r : Row) := max (max r.x r.y) (max r.z r.w)
def charge (t : List Row) (f : Row → Int) := (t.map (fun r => val (f r) r.p)).sum
theorem aggregate (t : List Row) :
    (t.map pre).sum ≤ (t.map Row.p).sum +
      charge t Row.x + charge t Row.y + charge t Row.z + charge t Row.w := by
  unfold charge pre
  induction t with
  | nil => simp
  | cons a t ih =>
    have h := each a.x a.y a.z a.w a.p
    simp only [List.map_cons,List.sum_cons]
    omega

theorem shared (t : List Row) (a b c d : Int)
    (hx : charge t Row.x ≤ a) (hy : charge t Row.y ≤ b)
    (hz : charge t Row.z ≤ c) (hw : charge t Row.w ≤ d) :
    (t.map pre).sum ≤ (t.map Row.p).sum+a+b+c+d := by
  have := aggregate t; omega
theorem independent_bound (x y a b : Int) (hx : x≤a) (hy : y≤b) : x+y≤a+b := by omega
theorem best_of_two (x a b : Int) (ha : x≤a) (hb : x≤b) : x≤min a b := by omega
theorem rescue (old alt proxy : Int) (h : alt≤proxy) :
    max old alt ≤ max old proxy := by omega
theorem exact_one (x y z w : Int) :
    max (max x y) (max z w) = max x (max y (max z w)) := by omega

-- A certificate using a price between the highest and second highest contributions.
theorem tight (x y z w p : Int) (h : p≤x) (a : y≤p) (b : z≤p) (c : w≤p) :
    x=p+val x p+val y p+val z p+val w p := by unfold val;omega
theorem one_lip (a b u : Int) :
    val a u - val b u ≤ max 0 (a-b) := by unfold val;omega
theorem stability (a b c d x y z w e : Int)
    (i : a-x≤e) (j : b-y≤e) (k : c-z≤e) (l : d-w≤e) :
    max (max a b) (max c d)-max (max x y) (max z w) ≤ e := by omega

-- Same decoder-visible side information must use the same table.
theorem common_penalty (a b x y : Int) : max (a+x) (b+y) ≤ max a b + max x y := by omega
theorem price_split (x y k t : Int) (h : k≤t) :
    max (x-t) (y-t) ≤ max (x-k) (y-k) := by omega
theorem paid (x a b : Int) : max (-a) (x-b)= -a + max 0 (x-(b-a)) := by omega
theorem order (x y a b : Int) (h : y≤x) :
    min b (max 0 (x-a)) ≥ min b (max 0 (y-a)) := by omega
end TQ10Dual
#print axioms TQ10Dual.each
#print axioms TQ10Dual.aggregate
#print axioms TQ10Dual.shared
#print axioms TQ10Dual.independent_bound
#print axioms TQ10Dual.best_of_two
#print axioms TQ10Dual.rescue
#print axioms TQ10Dual.exact_one
#print axioms TQ10Dual.tight
#print axioms TQ10Dual.one_lip
#print axioms TQ10Dual.stability
#print axioms TQ10Dual.common_penalty
#print axioms TQ10Dual.price_split
#print axioms TQ10Dual.paid
#print axioms TQ10Dual.order
