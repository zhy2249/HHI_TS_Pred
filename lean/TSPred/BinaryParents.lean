module
public import TSPred.PpsRegret

@[expose] public section
namespace TSPred.R8Minimax.Binary

/-- Signed CF10 advantage of putting v first versus the identity rank. -/
def delta (cost : Nat → Nat) (v a : Nat) : Int :=
  (cost (encodeLevel 0 a) : Int) - (cost (encodeLevel v a) : Int)

def gap (cost : Nat → Nat) (v : Nat) (xs : List Nat) : Int :=
  (total cost xs 0 : Int) - (total cost xs v : Int)

def lo (d : Nat → Int) (xs : List Nat) := xs.foldr (fun a rest => min (d a) rest) 0
def hi (d : Nat → Int) (xs : List Nat) := xs.foldr (fun a rest => max (d a) rest) 0

private theorem fold_peak_le (f : α → Nat) (xs : List α) (start b : Nat) :
    xs.foldl (fun n a => max n (f a)) start ≤ b ↔ start ≤ b ∧ ∀ a ∈ xs, f a ≤ b := by
  induction xs generalizing start with
  | nil => simp
  | cons a xs ih => simp [ih, Nat.max_le, and_assoc]

private theorem lo_condition (d : Nat → Int) (xs : List Nat) (g b : Int) :
    g - lo d xs ≤ b ↔ g ≤ b ∧ ∀ a ∈ xs, g - d a ≤ b := by
  induction xs with
  | nil => simp [lo]
  | cons a xs ih =>
    change g - min (d a) (lo d xs) ≤ b ↔ _
    have eq : g - min (d a) (lo d xs) ≤ b ↔ g - d a ≤ b ∧ g - lo d xs ≤ b := by omega
    rw [eq, ih]
    simp [and_left_comm]

private theorem hi_condition (d : Nat → Int) (xs : List Nat) (g b : Int) :
    hi d xs - g ≤ b ↔ -g ≤ b ∧ ∀ a ∈ xs, d a - g ≤ b := by
  induction xs with
  | nil => simp [hi]
  | cons a xs ih =>
    change max (d a) (hi d xs) - g ≤ b ↔ _
    have eq : max (d a) (hi d xs) - g ≤ b ↔ d a - g ≤ b ∧ hi d xs - g ≤ b := by omega
    rw [eq, ih]
    simp [and_left_comm]

theorem deleted_gap (cost : Nat → Nat) (xs : List Nat) (v i : Nat) (idx : i < xs.length) :
    gap cost v (xs.eraseIdx i) = gap cost v xs - delta cost v xs[i] := by
  have a := erase_loss cost xs 0 i idx
  have b := erase_loss cost xs v i idx
  unfold gap delta
  omega

private theorem all_scenarios (P : List Nat → Prop) (xs : List Nat) :
    (∀ s ∈ scenarios xs, P s) ↔ P xs ∧ ∀ i, i < xs.length → P (xs.eraseIdx i) := by
  simp [scenarios]

private theorem all_positions (P : Nat → Prop) (xs : List Nat) :
    (∀ i (h : i < xs.length), P xs[i]) ↔ ∀ a ∈ xs, P a := by
  constructor
  · intro h a mem
    obtain ⟨i,hi,rfl⟩ := List.getElem_of_mem mem
    exact h i hi
  · intro h i hi
    exact h _ (List.getElem_mem ..)

private theorem all_deleted_gap (cost : Nat → Nat) (xs : List Nat) (v : Nat) (P : Int → Prop) :
    (∀ i, i < xs.length → P (gap cost v (xs.eraseIdx i))) ↔
    ∀ a ∈ xs, P (gap cost v xs - delta cost v a) := by
  rw [← all_positions (fun a => P (gap cost v xs - delta cost v a)) xs]
  constructor <;> intro H i h <;> simpa only [deleted_gap cost xs v i h] using H i h

private theorem minimum_two (cost : Nat → Nat) (s : List Nat) (v : Nat) :
    scenarioMin cost s [0,v] = min (total cost s 0) (total cost s v) := by
  simp [scenarioMin]

/-- Exact maximum regret of identity using the original P0 across every deletion. -/
theorem identity_risk (cost : Nat → Nat) (xs : List Nat) (v : Nat) (ps : candidates xs = [0,v]) :
    regret cost xs 0 = (gap cost v xs - lo (delta cost v) xs).toNat := by
  suffices bounds : ∀ b : Nat, regret cost xs 0 ≤ b ↔ (gap cost v xs - lo (delta cost v) xs).toNat ≤ b from
    Nat.le_antisymm ((bounds _).2 (Nat.le_refl _)) ((bounds _).1 (Nat.le_refl _))
  intro b
  unfold regret
  simp only [ps,fold_peak_le,Nat.zero_le,true_and,minimum_two]
  have reduce (s : List Nat) : total cost s 0 - min (total cost s 0) (total cost s v) ≤ b ↔ gap cost v s ≤ (b : Int) := by
    unfold gap; omega
  simp only [reduce,all_scenarios]
  rw [all_deleted_gap cost xs v (fun g => g ≤ (b : Int))]
  rw [Int.toNat_le]
  exact (lo_condition (delta cost v) xs (gap cost v xs) b).symm

/-- Exact maximum regret of v using the same two original candidates. -/
theorem level_risk (cost : Nat → Nat) (xs : List Nat) (v : Nat) (ps : candidates xs = [0,v]) :
    regret cost xs v = (hi (delta cost v) xs - gap cost v xs).toNat := by
  suffices bounds : ∀ b : Nat, regret cost xs v ≤ b ↔ (hi (delta cost v) xs - gap cost v xs).toNat ≤ b from
    Nat.le_antisymm ((bounds _).2 (Nat.le_refl _)) ((bounds _).1 (Nat.le_refl _))
  intro b
  unfold regret
  simp only [ps,fold_peak_le,Nat.zero_le,true_and,minimum_two]
  have reduce (s : List Nat) : total cost s v - min (total cost s 0) (total cost s v) ≤ b ↔ -gap cost v s ≤ (b : Int) := by
    unfold gap; omega
  simp only [reduce,all_scenarios]
  rw [all_deleted_gap cost xs v (fun g => -g ≤ (b : Int))]
  simp only [Int.neg_sub]
  rw [Int.toNat_le]
  exact (hi_condition (delta cost v) xs (gap cost v xs) b).symm

/-- These are the only two differences needed by the C++ three-price cache. -/
def cached (cost : Nat → Nat) (v a : Nat) : Int :=
  if a = v then (cost v : Int) - cost 1 else (cost 1 : Int) - cost 2

theorem cached_delta (cost : Nat → Nat) (v a : Nat) (hv : 1 < v) (ha : a = 1 ∨ a = v) :
    cached cost v a = delta cost v a := by
  rcases ha with h1 | h2 <;> subst a <;> simp [cached,delta,encodeLevel,show v ≠ 0 by omega,show 1 ≠ v by omega,hv]

theorem sum_deltas (cost : Nat → Nat) (v : Nat) (xs : List Nat) :
    (xs.map (delta cost v)).sum = gap cost v xs := by
  induction xs with
  | nil => simp [gap,total]
  | cons a xs ih =>
    simp only [List.map_cons,List.sum_cons,ih]
    unfold gap delta
    simp only [total,List.map_cons,List.sum_cons,Int.natCast_add]
    omega

private theorem hi_nonnegative (d : Nat → Int) (xs : List Nat) : 0 ≤ hi d xs := by
  induction xs with
  | nil => simp [hi]
  | cons a xs ih => exact Int.le_trans ih (Int.le_max_right ..)

private theorem observed_max (cost : Nat → Nat) (v : Nat) (xs : List Nat) :
    (maxSaving cost 0 v xs : Int) = hi (delta cost v) xs := by
  induction xs with
  | nil => simp [maxSaving,hi]
  | cons a xs ih =>
    change ((max (saving cost 0 v a) (maxSaving cost 0 v xs) : Nat) : Int) =
      max (delta cost v a) (hi (delta cost v) xs)
    have nonneg := hi_nonnegative (delta cost v) xs
    unfold saving delta at *
    omega

def rawOfGap (g : Int) (cur v : Nat) := if 0 < g then v else if g < 0 then 0 else cur

private theorem better_self (r s : Nat → Nat) (cur a : Nat) : better r s cur a a = a := by simp [better]

private theorem two_decisions (r s : Nat → Nat) (cur v : Nat) (hc : cur = 0 ∨ cur = v) (hv : 0 < v) :
    better r s cur 0 v = if r v < r 0 then v else if r 0 < r v then 0
      else rawOfGap ((s 0 : Int) - s v) cur v := by
  rcases hc with h0 | h1 <;> subst cur <;> unfold better rawOfGap tieRank <;>
    simp only [show ¬v=0 by omega,show ¬0=v by omega,↓reduceIte] <;> grind

theorem raw_two (cost : Nat → Nat) (xs : List Nat) (cur v : Nat) (hc : cur = 0 ∨ cur = v)
    (hv : 0 < v) (ps : candidates xs = [0,v]) :
    rawWinner cost xs cur = rawOfGap (gap cost v xs) cur v := by
  simp only [rawWinner,ps,List.foldl_cons,List.foldl_nil,better_self]
  rw [two_decisions _ _ _ _ hc hv]
  unfold rawOfGap gap
  grind

theorem minimax_two (cost : Nat → Nat) (xs : List Nat) (cur v : Nat) (hc : cur = 0 ∨ cur = v)
    (hv : 0 < v) (ps : candidates xs = [0,v]) :
    winner cost xs cur =
    let g := gap cost v xs
    let risk0 := (g - lo (delta cost v) xs).toNat
    let riskV := (hi (delta cost v) xs - g).toNat
    if riskV < risk0 then v else if risk0 < riskV then 0 else rawOfGap g cur v := by
  simp only [winner,ps,List.foldl_cons,List.foldl_nil,better_self,two_decisions _ _ _ _ hc hv,
    identity_risk cost xs v ps,level_risk cost xs v ps,gap]
  rfl

def rejectTwo (g mx : Int) (cur v : Nat) : Nat :=
  let raw := rawOfGap g cur v
  if raw != cur && raw != 0 && g ≤ mx then 0 else raw

theorem reject_two (cost : Nat → Nat) (h : R16.Hood) (v : Nat) (hv : 0 < v)
    (dense : 3 ≤ (support h).length) (ps : candidates (support h) = [0,v])
    (hc : canonical (max h.l h.u) = 0 ∨ canonical (max h.l h.u) = v) :
    reject cost h = rejectTwo (gap cost v (support h)) (hi (delta cost v) (support h))
      (canonical (max h.l h.u)) v := by
  simp only [reject,Nat.not_lt.mpr dense,↓reduceIte,raw_two _ _ _ _ hc hv ps,rejectTwo]
  let xs := support h
  let cur := canonical (max h.l h.u)
  change (if rawOfGap (gap cost v xs) cur v != cur &&
               rejectMargin cost xs cur (rawOfGap (gap cost v xs) cur v) ≤ 0 then 0 else _) = _
  by_cases a : rawOfGap (gap cost v xs) cur v = cur
  · simp [a,cur,xs] at *
  by_cases z : rawOfGap (gap cost v xs) cur v = 0
  · simp [cur,xs] at z
    simp [cur,xs,z]
  have choice : rawOfGap (gap cost v xs) cur v = v := by
    unfold rawOfGap at *; split <;> grind
  have zero : cur = 0 := by change cur = 0 ∨ cur = v at hc; omega
  have mg : rejectMargin cost xs 0 v = gap cost v xs - hi (delta cost v) xs := by
    simp [rejectMargin,gap,observed_max]
  change (if _ then 0 else rawOfGap (gap cost v xs) cur v) =
    (if rawOfGap (gap cost v xs) cur v != cur && rawOfGap (gap cost v xs) cur v != 0 &&
      gap cost v xs ≤ hi (delta cost v) xs then 0 else rawOfGap (gap cost v xs) cur v)
  rw [choice,zero,mg]
  simp [show v ≠ 0 by omega]
  split <;> split <;> omega


/-- The C++ scan retains the last level above one and a sticky distinct-level flag. -/
structure Scan where
  last : Nat
  multiple : Bool
deriving DecidableEq, Repr

def observe (s : Scan) (a : Nat) : Scan :=
  if 1 < a then ⟨a, s.multiple || (s.last != 0 && a != s.last)⟩ else s

def scan (xs : List Nat) := xs.foldl observe ⟨0,false⟩

private theorem snocInduction {P : List Nat → Prop} (xs : List Nat) (nil : P [])
    (append_singleton : ∀ ys a, P ys → P (ys ++ [a])) : P xs := by
  have rev (ys : List Nat) : P ys.reverse := by
    induction ys with
    | nil => exact nil
    | cons a ys ih => simpa using append_singleton ys.reverse a ih
  simpa using rev xs.reverse

theorem scan_invariant (xs : List Nat) :
    ((scan xs).last = 0 ∨ ((scan xs).last ∈ xs ∧ 1 < (scan xs).last)) ∧
    ((scan xs).multiple = false → ∀ a ∈ xs, a ≤ 1 ∨ a = (scan xs).last) := by
  induction xs using snocInduction with
  | nil => simp [scan]
  | append_singleton xs a ih =>
    have step : scan (xs ++ [a]) = observe (scan xs) a := by simp [scan]
    rw [step]
    rcases ih with ⟨prior,unary⟩
    by_cases high : 1 < a
    · simp only [observe,high,↓reduceIte]
      constructor
      · exact Or.inr ⟨by simp, trivial⟩
      · intro flag x mem
        have previous : (scan xs).multiple = false := by simpa using (Bool.or_eq_false_iff.mp flag).1
        have comparable : (scan xs).last = 0 ∨ a = (scan xs).last := by
          have z := (Bool.or_eq_false_iff.mp flag).2
          grind
        simp only [List.mem_append,List.mem_singleton] at mem
        rcases mem with m | rfl
        · have possible := unary previous x m
          omega
        · exact Or.inr rfl
    · simp only [observe,high,↓reduceIte]
      constructor
      · simpa [List.mem_append] using prior.imp_right (fun h => And.intro (Or.inl h.1) h.2)
      · intro flag x mem
        simp only [List.mem_append,List.mem_singleton] at mem
        rcases mem with m | rfl
        · exact unary flag x m
        · exact Or.inl (by omega)

private theorem erase_only (ys : List Nat) (v : Nat) (member : v ∈ ys) (only : ∀ a ∈ ys, a = v) :
    ys.eraseDups = [v] := by
  cases ys with
  | nil => simp at member
  | cons a ys =>
    have av := only a (by simp)
    subst a
    rw [List.eraseDups_cons]
    have rest : (ys.filter (fun b => !(b == v))) = [] := by
      apply List.filter_eq_nil_iff.mpr
      intro b mem
      simp [only b (by simp [mem])]
    simp [rest]

theorem binary_candidates (xs : List Nat) (v : Nat) (hv : 1 < v) (member : v ∈ xs)
    (only : ∀ a ∈ xs, a = 1 ∨ a = v) : candidates xs = [0,v] := by
  let tail := (xs.map canonical).filter fun b => !(b == 0)
  have cv : canonical v = v := by simp [canonical,show ¬v ≤ 1 by omega]
  have vmem : v ∈ tail := by
    apply List.mem_filter.mpr
    exact ⟨List.mem_map.mpr ⟨v,member,cv⟩,by simp [show v ≠ 0 by omega]⟩
  have singleton := erase_only tail v vmem (by
    intro a ha
    obtain ⟨hm,nonzero⟩ := List.mem_filter.mp ha
    obtain ⟨b,hb,rfl⟩ := List.mem_map.mp hm
    rcases only b hb with rfl | eq
    · simp [canonical] at nonzero
    · simpa [eq] using cv)
  unfold candidates
  rw [List.eraseDups_cons]
  change (0 :: tail.eraseDups).mergeSort = [0,v]
  simp [singleton]

theorem unit_candidates (xs : List Nat) (only : ∀ a ∈ xs, a ≤ 1) : candidates xs = [0] := by
  unfold candidates
  rw [List.eraseDups_cons]
  have rest : ((xs.map canonical).filter fun b => !(b == 0)) = [] := by
    apply List.filter_eq_nil_iff.mpr
    intro b hb
    obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hb
    simp [canonical,only a ha]
  simp [rest]

private theorem current_member (h : R16.Hood) : canonical (max h.l h.u) ∈ candidates (support h) := by
  simp only [candidates,List.mem_mergeSort,List.mem_eraseDups,List.mem_cons,List.mem_map]
  by_cases small : max h.l h.u ≤ 1
  · exact Or.inl (by simp [canonical,small])
  · right
    refine ⟨max h.l h.u,?_,rfl⟩
    have positive : max h.l h.u ≠ 0 := by omega
    apply List.mem_filter.mpr
    exact ⟨by rcases Nat.le_total h.l h.u with hl | hu
              · simp [Nat.max_eq_right hl]
              · simp [Nat.max_eq_left hu],
      by simpa using positive⟩

def fast (minimax : Bool) (cost : Nat → Nat) (h : R16.Hood) : Nat :=
  let xs := support h
  let cur := canonical (max h.l h.u)
  let shape := scan xs
  let v := shape.last
  if xs.length < 3 then (if xs.length = 2 ∧ 0 < h.l ∧ 0 < h.u then cur else 0)
  else if shape.multiple then (if minimax then select cost h else reject cost h)
  else if v = 0 then 0
  else
    let d := cached cost v
    let g := (xs.map d).sum
    if minimax then
      let r0 := (g - lo d xs).toNat
      let rv := (hi d xs - g).toNat
      if rv < r0 then v else if r0 < rv then 0 else rawOfGap g cur v
    else rejectTwo g (hi d xs) cur v


private theorem extrema_congr (xs : List Nat) (f d : Nat → Int) (eqf : ∀ a ∈ xs, f a = d a) :
    lo f xs = lo d xs ∧ hi f xs = hi d xs := by
  induction xs with
  | nil => simp [lo,hi]
  | cons a xs ih =>
    rcases ih (fun x m => eqf x (by simp [m])) with ⟨l,h⟩
    change min (f a) (lo f xs) = min (d a) (lo d xs) ∧ max (f a) (hi f xs) = max (d a) (hi d xs)
    simp [eqf a (by simp),l,h]

theorem fast_equivalent (minimax : Bool) (cost : Nat → Nat) (h : R16.Hood) :
    fast minimax cost h = if minimax then select cost h else reject cost h := by
  let xs := support h
  let cur := canonical (max h.l h.u)
  let v := (scan xs).last
  by_cases s : xs.length < 3
  · have sparse : (support h).length < 3 := s
    cases minimax <;> simp [fast,select,reject,sparse]
  have dense : 3 ≤ (support h).length := Nat.le_of_not_gt s
  have ns : ¬(support h).length < 3 := s
  by_cases many : (scan xs).multiple
  · simp [fast,ns,show (scan (support h)).multiple = true from many]
  have unique := (scan_invariant xs).2 (by simpa using many)
  have cmem := current_member h
  have single : (scan (support h)).multiple = false := by simpa using many
  by_cases empty : v = 0
  · have units := unit_candidates xs (fun a m => by have known := unique a m; change (a ≤ 1 ∨ a = v) at known; omega)
    change candidates (support h) = [0] at units
    have curZero : canonical (max h.l h.u) = 0 := by simpa [units] using cmem
    have ez : (scan (support h)).last = 0 := empty
    cases minimax <;> simp [fast,ns,single,ez,reject,select,winner,rawWinner,units,curZero,better_self]
  have ⟨vm,hv⟩ : v ∈ xs ∧ 1 < v := (scan_invariant xs).1.resolve_left empty
  have only (a : Nat) (mem : a ∈ xs) : a = 1 ∨ a = v := by
    have ne : a ≠ 0 := by simpa using (List.mem_filter.mp mem).2
    have known := unique a mem
    change a ≤ 1 ∨ a = v at known
    omega
  have pair := binary_candidates xs v hv vm only
  have hc : cur = 0 ∨ cur = v := by simpa [xs,pair] using (show cur ∈ candidates xs from cmem)
  have eqf := fun a m => cached_delta cost v a hv (only a m)
  have sums : (xs.map (cached cost v)).sum = gap cost v xs := by
    rw [List.map_congr_left eqf,sum_deltas]
  obtain ⟨lows,highs⟩ := extrema_congr xs _ _ eqf
  simp only [fast,ns,single,Bool.false_eq_true,↓reduceIte]
  change (if v = 0 then 0 else _) = _
  rw [ite_eq_right empty]
  cases minimax with
  | false =>
    simp only [Bool.false_eq_true,↓reduceIte,← show support h = xs from rfl] at *
    rw [sums,highs]
    exact (reject_two cost h v (by omega) dense pair hc).symm
  | true =>
    simp only [↓reduceIte]
    change (let g := (xs.map (cached cost v)).sum; _) = select cost h
    simp only [select,← show xs = support h from rfl,← show v = (scan xs).last from rfl]
    rw [sums,lows,highs]
    simp only [s,↓reduceIte]
    exact (minimax_two cost xs cur v hc (by omega) pair).symm

/-- Every arithmetic prefix accumulated by the native loop, including a hypothetical
    full five-position gain plus the largest magnitude of a deleted contribution. -/
theorem cache_machine_bounds (t : Table) (k v : Nat) (xs : List Nat)
    (hk : k ≤ 8) (ht : tableWithin t 4294967295) (hv : v ≤ 32768) (n : xs.length ≤ 5) :
    let d := cached (cf10 t k 15) v
    let g := (xs.map d).sum
    (-(2^63 : Int) < g ∧ g < 2^63) ∧
    (-(2^63 : Int) < g - lo d xs ∧ g - lo d xs < 2^63) ∧
    (-(2^63 : Int) < hi d xs - g ∧ hi d xs - g < 2^63) := by
  let d := cached (cf10 t k 15) v
  have cost1 := cf10_bound t k 1 hk (by decide) ht
  have cost2 := cf10_bound t k 2 hk (by decide) ht
  have costV := cf10_bound t k v hk hv ht
  have each (a : Nat) : -(2^35 : Int) ≤ d a ∧ d a ≤ 2^35 := by
    unfold d cached
    split <;> omega
  have bounds (ys : List Nat) :
      -(ys.length : Int)*2^35 ≤ (ys.map d).sum ∧ (ys.map d).sum ≤ (ys.length : Int)*2^35 ∧
      -(2^35 : Int) ≤ lo d ys ∧ lo d ys ≤ 0 ∧ 0 ≤ hi d ys ∧ hi d ys ≤ 2^35 := by
    induction ys with
    | nil => simp [lo,hi]
    | cons a ys ih =>
      have ea := each a
      have l : lo d (a::ys) = min (d a) (lo d ys) := rfl
      have h : hi d (a::ys) = max (d a) (hi d ys) := rfl
      simp only [List.length_cons,Int.natCast_add,Int.cast_ofNat_Int,
        List.map_cons,List.sum_cons,l,h]
      omega
  have all := bounds xs
  change (-(2^63 : Int) < (xs.map d).sum ∧ (xs.map d).sum < 2^63) ∧ _
  change (-(2^63 : Int) < (xs.map d).sum ∧ (xs.map d).sum < 2^63) ∧
    (-(2^63 : Int) < (xs.map d).sum - lo d xs ∧ (xs.map d).sum - lo d xs < 2^63) ∧
    (-(2^63 : Int) < hi d xs - (xs.map d).sum ∧ hi d xs - (xs.map d).sum < 2^63)
  omega


theorem scan_support (h : R16.Hood) : scan (support h) = scan [h.l,h.u,h.d,h.ll,h.uu] := by
  have dropZeros (xs : List Nat) (s : Scan) : (xs.filter (· != 0)).foldl observe s = xs.foldl observe s := by
    induction xs generalizing s with
    | nil => rfl
    | cons a xs ih =>
      by_cases zero : a = 0
      · subst a; simpa [observe] using ih s
      · simp [zero,ih]
  exact dropZeros _ _

theorem fast_legal (minimax : Bool) (cost : Nat → Nat) (h : R16.Hood) (limit level cutoff : Nat)
    (bdpcm : Bool) (legal : legalHood h limit) (bounded : level ≤ limit) :
    R16.forward ⟨fast minimax cost h,false⟩ level cutoff bdpcm ≤ limit := by
  apply R16.legal_symbol _ _ _ _ _ _ bounded
  rw [fast_equivalent]
  cases minimax
  · exact reject_bound cost h limit legal
  · exact selected_bound cost h limit legal

theorem fast_signed (minimax : Bool) (cost : Nat → Nat) (h : R16.Hood) (q : Int) (cutoff : Nat) (bdpcm : Bool) :
    let act : R16.Action := ⟨fast minimax cost h,false⟩
    R16.withSign (decide (q < 0))
      (R16.inverse act (R16.joinMagnitude (R16.splitMagnitude (R16.forward act q.natAbs cutoff bdpcm) cutoff) cutoff)
        cutoff bdpcm) = q := R16.signed_reconstruction _ _ _ _

end TSPred.R8Minimax.Binary
