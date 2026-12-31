module

public import ATG5.Arithmetic

/-! Uniform circular pruning with simultaneous control of all levels. -/
public section
namespace ATG5
open Finset

def offset (n s x : ℕ) : ℕ := if s ≤ x then x-s else n+x-s
def window (n s l : ℕ) := (range n).filter fun x => offset n s x < l

theorem hits (n l x : ℕ) (hx : x < n) (hl : l ≤ n) :
    #((range n).filter fun s => x ∈ window n s l) = l := by
  conv => rhs; rw [← card_range l]
  refine card_bij (fun s _ => offset n s x) ?_ ?_ ?_
  · simp [window,hx]
  · intro s hs t ht e
    have hs' := mem_range.mp (mem_filter.mp hs).1
    have ht' := mem_range.mp (mem_filter.mp ht).1
    unfold offset at e
    split_ifs at e <;> omega
  · intro r hr
    have h := mem_range.mp hr
    let s := if r ≤ x then x-r else n+x-r
    have he : offset n s x = r := by
      unfold offset s
      split_ifs <;> omega
    refine ⟨s, ?_, he⟩
    have hs : s < n := by unfold s; split <;> omega
    simp [window,he,h,hx,hs]

theorem size_window (n l s : ℕ) (hs : s < n) (hl : l ≤ n) :
    #(window n s l) = l := by
  conv => rhs; rw [← card_range l]
  refine card_bij (fun x _ => offset n s x) ?_ ?_ ?_
  · simp [window]
  · intro x hx y hy e
    have hx' := mem_range.mp (mem_filter.mp hx).1
    have hy' := mem_range.mp (mem_filter.mp hy).1
    unfold offset at e
    split_ifs at e <;> omega
  · intro r hr
    have h := mem_range.mp hr
    let x := if s+r < n then s+r else s+r-n
    have he : offset n s x = r := by
      unfold offset x
      split_ifs <;> omega
    refine ⟨x, ?_, he⟩
    have hx : x < n := by unfold x; split <;> omega
    simp [window,he,h,hx]

/-- In leaf order, each node is an interval. No node crosses a boundary
unless it contains one of the two end leaves. -/
def intervals {B : Type*} (f : ℕ → B) (n : ℕ) : Prop :=
  ∀ x y z, x ≤ y → y ≤ z → z < n → f x = f z → f y = f x

private theorem inner {B : Type*} (f : ℕ → B) (n l s t x y : ℕ)
    (hf : intervals f n) (hs : s < n) (ht : t < n) (hx : x < n) (hy : y < n)
    (htl : offset n s t + 1 = l) (hxl : offset n s x < l)
    (he : f x = f y) (hne : f x ≠ f s) (hne' : f x ≠ f t) :
    offset n s y < l := by
  have a : ¬(x ≤ s ∧ s ≤ y) := fun h => hne (hf x s y h.1 h.2 hy he).symm
  have b : ¬(y ≤ s ∧ s ≤ x) := fun h => hne ((hf y s x h.1 h.2 hx he.symm).trans he.symm).symm
  have c : ¬(x ≤ t ∧ t ≤ y) := fun h => hne' (hf x t y h.1 h.2 hy he).symm
  have d : ¬(y ≤ t ∧ t ≤ x) := fun h => hne' ((hf y t x h.1 h.2 hx he.symm).trans he.symm).symm
  unfold offset at *
  split_ifs at * <;> omega

/-- The exact integer form of the two-boundary bound in B4. -/
theorem pruning {B : Type*} [DecidableEq B] (f : ℕ → B) (n l s d : ℕ)
    (hf : intervals f n) (hs : s < n) (hl : l ≤ n) (hl' : 2 ≤ l)
    (hd : ∀ a ∈ (range n).image f, d ≤ #((range n).filter fun x => f x = a)) :
    (#((window n s l).image f)-2)*d ≤ l-2 := by
  let t := if s+l ≤ n then s+l-1 else s+l-1-n
  have ht : t < n := by unfold t; split <;> omega
  have hst : s ≠ t := by unfold t; split <;> omega
  have htl : offset n s t + 1 = l := by unfold offset t; split_ifs <;> omega
  let W := window n s l
  have hw : W ⊆ range n := filter_subset _ _
  have hEnds : ({s,t} : Finset ℕ) ⊆ W := by
    intro x hx
    simp at hx
    rcases hx with h|h <;> subst x
    · exact mem_filter.mpr ⟨mem_range.mpr hs, by simp [offset]; omega⟩
    · exact mem_filter.mpr ⟨mem_range.mpr ht, by omega⟩
  let A := W.image f \ {f s, f t}
  have sub : ((range n).filter fun y => f y ∈ A) ⊆ W \ {s,t} := by
    intro y hy
    obtain ⟨hy',ha⟩ := mem_filter.mp hy
    obtain ⟨he,hne⟩ := mem_sdiff.mp ha
    obtain ⟨x,hx,ex⟩ := mem_image.mp he
    simp only [mem_insert,mem_singleton,not_or] at hne
    have hh := inner f n l s t x y hf hs ht (mem_range.mp (hw hx)) (mem_range.mp hy')
      htl (mem_filter.mp hx).2 ex (ex ▸ hne.1) (ex ▸ hne.2)
    refine mem_sdiff.mpr ⟨mem_filter.mpr ⟨hy',hh⟩,?_⟩
    simp only [mem_insert,mem_singleton,not_or]
    exact ⟨fun h => hne.1 (congrArg f h), fun h => hne.2 (congrArg f h)⟩
  have num : #(W.image f) - 2 ≤ #A := by
    have h1 : W.image f ⊆ A ∪ {f s,f t} := by
      intro a ha
      by_cases e : a ∈ ({f s,f t}: Finset B)
      · exact mem_union_right _ e
      · exact mem_union_left _ (mem_sdiff.mpr ⟨ha,e⟩)
    have h2 := (card_le_card h1).trans (card_union_le _ _)
    have h3 := card_insert_le (f s) ({f t}:Finset B)
    rw [card_singleton] at h3
    omega
  calc
    _ ≤ #A*d := Nat.mul_le_mul_right _ num
    _ = ∑ _a ∈ A, d := by simp
    _ ≤ ∑ a ∈ A, #((range n).filter fun x => f x = a) := by
      refine sum_le_sum fun a ha => hd a ?_
      exact image_mono f hw (mem_sdiff.mp ha).1
    _ = _ := sum_card_fiberwise_eq_card_filter _ _ _
    _ ≤ #(W \ {s,t}) := card_le_card sub
    _ = l-2 := by
      rw [card_sdiff_of_subset hEnds, card_pair hst]
      exact congrArg (fun v => v-2) (size_window n l s hs hl)

end ATG5
