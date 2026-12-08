module
public import TSPred.Minimax

@[expose] public section
namespace TSPred.R8Minimax

/-- Bound on exactly the five absolute coefficient values read by the native predictor. -/
def legalHood (h : R16.Hood) (limit : Nat) : Prop :=
  ∀ x ∈ [h.l,h.u,h.d,h.ll,h.uu], x ≤ limit

private theorem canonical_le (p : Nat) : canonical p ≤ p := by
  unfold canonical
  split <;> omega

private theorem candidate_le (xs : List Nat) (limit p : Nat) (bound : ∀ x ∈ xs, x ≤ limit)
    (member : p ∈ candidates xs) : p ≤ limit := by
  have hp : p ∈ 0 :: xs.map canonical := by simpa [candidates,List.mem_eraseDups] using member
  rcases List.mem_cons.mp hp with h | h
  · omega
  · obtain ⟨x,hx,rfl⟩ := List.mem_map.mp h
    exact Nat.le_trans (canonical_le x) (bound x hx)

theorem selected_bound (cost : Nat → Nat) (h : R16.Hood) (limit : Nat) (legal : legalHood h limit) :
    select cost h ≤ limit := by
  by_cases dense : 3 ≤ (support h).length
  · apply candidate_le (support h) limit _ _ (dense_feasible cost h dense)
    intro x hx
    exact legal x (List.mem_filter.mp hx).1
  · have left := legal h.l (by simp)
    have up := legal h.u (by simp)
    simp only [select,Nat.lt_of_not_ge dense,↓reduceIte]
    split
    · exact Nat.le_trans (canonical_le _) (Nat.max_le.mpr ⟨left,up⟩)
    · omega

theorem sparse_min_bound (cost : Nat → Nat) (h : R16.Hood) (limit : Nat) (legal : legalHood h limit) :
    selectSparseMin cost h ≤ limit := by
  by_cases sparse : onlyDirect h
  · rw [sparse_min_value cost h sparse]
    exact Nat.le_trans (canonical_le _) (Nat.le_trans (Nat.min_le_left ..) (legal h.l (by simp)))
  · rw [sparse_min_equiv_else cost h sparse]
    exact selected_bound cost h limit legal

/-- Covers each native cutoff, including the untouched bypass and BDPCM paths. -/
theorem sparse_min_legal_symbol (cost : Nat → Nat) (h : R16.Hood) (limit a cutoff : Nat) (bdpcm : Bool)
    (legal : legalHood h limit) (ha : a ≤ limit) :
    R16.forward ⟨selectSparseMin cost h,false⟩ a cutoff bdpcm ≤ limit :=
  R16.legal_symbol _ _ _ _ _ (sparse_min_bound cost h limit legal) ha

theorem sparse_min_signed_reconstruction (cost : Nat → Nat) (h : R16.Hood) (q : Int) (cutoff : Nat) (bdpcm : Bool) :
    let act : R16.Action := ⟨selectSparseMin cost h,false⟩
    R16.withSign (decide (q < 0))
      (R16.inverse act (R16.joinMagnitude (R16.splitMagnitude (R16.forward act q.natAbs cutoff bdpcm) cutoff) cutoff)
        cutoff bdpcm) = q :=
  R16.signed_reconstruction _ _ _ _

end TSPred.R8Minimax
