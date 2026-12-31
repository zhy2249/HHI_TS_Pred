import Std
namespace TQ9DP
variable {S A : Type}
-- Time may be stored in S. Missing successors are removed from the legal action set.
def future (next : S → A → S) (fee : S → A → Int) : S → List A → Int
| _, [] => 0
| s, a::xs => fee s a + future next fee (next s a) xs

theorem one_suffix (step : S → A → S) (f : S → A → Int) (x y : Int)
    (s t : S) (e : s=t) (h : x≤y) (l : List A) :
    x+future step f s l ≤ y+future step f t l := by subst t; omega

theorem quotient_paths (step : S → A → S) (f : S → A → Int) (same : S → S → Prop)
    (closed : ∀ s t a, same s t → same (step s a) (step t a))
    (fees : ∀ s t a, same s t → f s a=f t a)
    (l : List A) (s t : S) (p : same s t) :
    future step f s l = future step f t l := by
  induction l generalizing s t with
  | nil => rfl
  | cons a l ih =>
    simp only [future,fees s t a p,ih _ _ (closed _ _ _ p)]

theorem bellman (step : S → A → S) (f : S → A → Int) (s : S)
    (a b : A) (u v : List A)
    (h : f s a + future step f (step s a) u ≤ f s b + future step f (step s b) v) :
    future step f s (a::u) ≤ future step f s (b::v) := h

-- Concatenation is optimal among all equal-length suffixes if every first action
-- is compared with its own optimal continuation of that length.
theorem bellman_stage (step : S → A → S) (f : S → A → Int) (s : S)
    (pick : A) (u : A → List A) (n : Nat)
    (ih : ∀ a v, List.length v=n →
       future step f (step s a) (u a) ≤ future step f (step s a) v)
    (h : ∀ a, f s pick + future step f (step s pick) (u pick) ≤
      f s a + future step f (step s a) (u a))
    (ws : List A) (sz : ws.length=n+1) :
    future step f s (pick::u pick) ≤ future step f s ws := by
  cases ws with
  | nil => simp at sz
  | cons b v =>
    simp at sz
    have a := ih b v sz
    have c := h b
    simp only [future]
    omega

-- Exact one-column formula: route any of the 4 exits then minimize over all prefixes.
def m4 (a b c d : Int) := min (min a b) (min c d)
theorem merge_even (a b c d x y z : Int) :
    m4 (a+x) (b+y) (c+x) (d+z) = min (min a c+x) (min (b+y) (d+z)) := by
  unfold m4; omega

theorem merge_regret (a b x y e : Int) (h : a≤b) (d : x-y≤e) (p : 0≤e) :
    a+x-min (a+x) (b+y)≤e := by omega
theorem unsafe_prefix : (0:Int)<1 ∧ (0:Int)+2>1+0 := by decide

def loss (v alt : Int) := v-min v alt
theorem fallback (v alt : Int) : 0≤loss v alt := by unfold loss; omega
theorem extra (v a b : Int) : loss v (min a b)=max (loss v a) (loss v b) := by
  unfold loss; omega
theorem shortlist (v a b : Int) (h : a≤b) : loss v b ≤ loss v a := by
  unfold loss; omega
theorem two_families (v same changed : Int) :
    loss v (min same changed)-loss v same = max 0 (min v same-changed) := by
  unfold loss; omega

-- Unit-price upper bound: any selected item pays a price lambda. Sum over items.
theorem budget_item (g p : Int) (take : Bool) :
    (if take then g else 0) ≤ (if take then p else 0)+max 0 (g-p) := by
  cases take <;> simp <;> omega

theorem budget_sum (p : Int) (xs : List (Bool × Int)) :
    (xs.map (fun t => if t.1 then t.2 else 0)).sum ≤
    (xs.map (fun t => if t.1 then p else (0:Int))).sum +
    (xs.map (fun t => max 0 (t.2-p))).sum := by
  induction xs with
  | nil => simp
  | cons a l ih =>
    simp only [List.map_cons,List.sum_cons]
    have := budget_item a.2 p a.1
    omega

theorem goal_margin (observed charge need rest : Int) :
    observed-charge ≥ need ∧ rest≤charge ↔
      observed ≥ need+charge ∧ rest≤charge := by omega
end TQ9DP
#print axioms TQ9DP.one_suffix
#print axioms TQ9DP.quotient_paths
#print axioms TQ9DP.bellman
#print axioms TQ9DP.bellman_stage
#print axioms TQ9DP.merge_even
#print axioms TQ9DP.merge_regret
#print axioms TQ9DP.unsafe_prefix
#print axioms TQ9DP.fallback
#print axioms TQ9DP.extra
#print axioms TQ9DP.shortlist
#print axioms TQ9DP.two_families
#print axioms TQ9DP.budget_item
#print axioms TQ9DP.budget_sum
#print axioms TQ9DP.goal_margin
