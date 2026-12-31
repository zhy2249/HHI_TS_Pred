module
public import ATG6A1.Range
/-! H3.  A common sequence of admissible rows and bin outcomes can
force an arbitrarily large signed shift difference in either direction. -/
public section
namespace ATG6A1
inductive Act where
  | m0 | l2 | l3 | m248

open Act
def next : Act → ℕ → ℕ
  | m0 => rot
  | l2 => fun v => 64*(v*2/512+1)
  | l3 => lps3
  | m248 => step248
def price : Act → ℕ → ℕ
  | m0 => fun v => if v ≤ 256 then 1 else 0
  | l2 | l3 => fun _ => 6
  | m248 => fun v => 1 - idle248 v

def finish : List Act → ℕ → ℕ
  | [],v => v
  | a::as,v => finish as (next a v)
def spent : List Act → ℕ → ℕ
  | [],_ => 0
  | a::as,v => price a v + spent as (next a v)

theorem concat (a b : List Act) (v : ℕ) :
    finish (a++b) v = finish b (finish a v) ∧
    spent (a++b) v = spent a v + spent b (finish a v) := by
  induction a generalizing v with
  | nil => simp [finish,spent]
  | cons h t ih =>
    simp only [List.cons_append,finish,spent]
    obtain ⟨f,g⟩ := ih (next h v)
    rw [f,g,add_assoc]
    exact ⟨rfl,rfl⟩

def rep (a : Act) : ℕ → List Act
  | 0 => []
  | n+1 => rep a n ++ [a]

theorem rotate (v n : ℕ) (h : 256 ≤ v) (u : v ≤ 510) :
    finish (rep m0 n) v = turn v n := by
  induction n with
  | zero => exact (turn_zero v h u).symm
  | succ n ih =>
    rw [rep, (concat _ _ _).1, ih, turn_step _ _ h u]
    rfl

theorem high_pair (v w : ℕ) (hv : 256 ≤ v) (hv' : v ≤ 510)
    (hw : 256 ≤ w) (hw' : w ≤ 510) (h : v ≠ w) :
    ∃ l, finish l v = 64 ∧ finish l w = 128 := by
  obtain ⟨n,_,h1,h2,h3,h4⟩ := separate v w hv hv' hw hw' h
  refine ⟨rep m0 n ++ [l3,l3],?_⟩
  rw [(concat _ _ v).1,(concat _ _ w).1,rotate _ _ hv hv',rotate _ _ hw hw']
  exact split_high _ _ h1 h2 h3 h4

theorem raise_pair (fuel v w : ℕ) (hv : widthGood v) (hw : widthGood w) (diff : v ≠ w)
    (hf : 256 ≤ w + fuel) :
    ∃ l, 256 ≤ finish l v ∧ finish l v ≤ 510 ∧
         256 ≤ finish l w ∧ finish l w ≤ 510 ∧ finish l v ≠ finish l w := by
  unfold widthGood at hv hw
  induction fuel generalizing v w with
  | zero =>
    by_cases h : 256 ≤ v
    · exact ⟨[],h,hv.2,by simp [finish]; omega,hw.2,diff⟩
    · refine ⟨[l2,m0,m0,m0],?_⟩
      have h1 : next l2 v = 64 := by simp [next]; omega
      have h2 : next l2 w = 128 := by simp [next]; omega
      simp only [finish,h1,h2]
      decide
  | succ fuel ih =>
    by_cases x : 256 ≤ v
    · by_cases y : 256 ≤ w
      · exact ⟨[],x,hv.2,y,hw.2,diff⟩
      · refine ⟨[l2,m0,m0,m0],?_⟩
        have h1 : next l2 v = 128 := by simp [next]; omega
        have h2 : next l2 w = 64 := by simp [next]; omega
        simp only [finish,h1,h2]
        decide
    · by_cases y : 256 ≤ w
      · refine ⟨[l2,m0,m0,m0],?_⟩
        have h1 : next l2 v = 64 := by simp [next]; omega
        have h2 : next l2 w = 128 := by simp [next]; omega
        simp only [finish,h1,h2]
        decide
      · have eq1 : next m0 v = 2*(v-1) := by simp [next,rot,show v ≤ 256 by omega]
        have eq2 : next m0 w = 2*(w-1) := by simp [next,rot,show w ≤ 256 by omega]
        obtain ⟨l,hl⟩ := ih (next m0 v) (next m0 w) (by omega) (by omega)
          (by omega) (by omega)
        exact ⟨m0::l,hl⟩

theorem steer (v w : ℕ) (hv : widthGood v) (hw : widthGood w) (h : v ≠ w) :
    ∃ l, finish l v = 64 ∧ finish l w = 128 := by
  obtain ⟨u,a,b,c,d,e⟩ := raise_pair 256 v w hv hw h (by omega)
  obtain ⟨p,g,j⟩ := high_pair _ _ a b c d e
  exact ⟨u++p,by rw [(concat _ _ _).1];exact g,by rw [(concat _ _ _).1];exact j⟩

theorem suffix_cost (v n : ℕ) :
    finish (rep m248 n) v = after248 v n ∧
    spent (rep m248 n) v + idles v n = n := by
  induction n with
  | zero => simp [rep,finish,spent,idles,after248]
  | succ n ih =>
    rw [rep,(concat _ _ _).1,(concat _ _ _).2,ih.1]
    refine ⟨rfl,?_⟩
    have e : idle248 (after248 v n) ≤ 1 := by unfold idle248; split <;> omega
    simp only [spent,price,idles]
    omega

theorem full_divergence (v w B : ℕ) (hv : widthGood v) (hw : widthGood w)
    (hne : v ≠ w) : ∃ l, spent l w + B < spent l v := by
  obtain ⟨a,h1,h2⟩ := steer v w hv hw hne
  let n := 255*(B+spent a w)+511
  have large : B+spent a w < idles 128 n := unbounded 128 _ (by decide) (by decide)
  have zero (k : ℕ) : after248 64 k = 64 ∧ idles 64 k = 0 := by
    induction k with
    | zero => exact ⟨rfl,rfl⟩
    | succ k ih => rw [after248,idles,ih.1,ih.2,trapped.1,trapped.2]; exact ⟨rfl,rfl⟩
  refine ⟨a ++ rep m248 n,?_⟩
  rw [(concat _ _ v).2,(concat _ _ w).2,h1,h2]
  have f := (suffix_cost 64 n).2
  have g := (suffix_cost 128 n).2
  have t := (zero n).2
  omega
end ATG6A1
