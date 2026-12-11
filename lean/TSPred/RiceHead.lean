module
public import Std
@[expose] public section
namespace TSPred.RiceHead

def kept (k : Nat) := min 3 k
def unitLow (k : Nat) := 2^(k-kept k)
def heads (k : Nat) := 5*2^(kept k)
def head (k r : Nat) := r / unitLow k
def low (k r : Nat) := r % unitLow k
def join (k h t : Nat) := h*unitLow k+t
def short (k r : Nat) := decide (head k r < heads k)
def nativeHeadLen (k h : Nat) := 1+kept k + h/(2^kept k)
def nativeLen (k r : Nat) := 1+k +r/2^k

theorem units (k : Nat) : 2^(kept k)*unitLow k = 2^k := by
  unfold unitLow;rw [←Nat.pow_add];congr 1; unfold kept;omega

theorem cutoff (k r : Nat) : head k r < heads k ↔ r < 5*2^k := by
  unfold head heads
  rw [Nat.div_lt_iff_lt_mul (by exact Nat.two_pow_pos _ : 0<unitLow k),Nat.mul_assoc,units]

theorem recovered (k r : Nat) : join k (head k r) (low k r)=r := by
  unfold join head low
  exact Nat.div_add_mod' r (unitLow k)

theorem parts (k h t : Nat) (valid : t<unitLow k) :
    head k (join k h t)=h ∧ low k (join k h t)=t := by
  have pos : 0<unitLow k:=Nat.two_pow_pos _
  constructor
  · unfold head join; rw [Nat.add_comm,Nat.add_mul_div_right _ _ pos,Nat.div_eq_of_lt valid,Nat.zero_add]
  · simp [low,join,Nat.mod_eq_of_lt valid]

theorem len_parts (k r : Nat) : nativeHeadLen k (head k r)+(k-kept k)=nativeLen k r := by
  unfold nativeHeadLen nativeLen head
  rw [Nat.div_div_eq_div_mul,Nat.mul_comm (unitLow k) _,units]
  unfold kept;omega

/-- f is a permutation of the indicated finite head alphabet. Its inverse
    leaves all escape words unchanged. Low Rice bits remain present verbatim. -/
def remap (k : Nat) (f : Nat → Nat) (r : Nat) :=
  if head k r < heads k then join k (f (head k r)) (low k r) else r

theorem inverse (k : Nat) (f g : Nat → Nat)
    (inside : ∀ h, h<heads k → f h<heads k)
    (undo : ∀ h, h<heads k → g (f h)=h) (r : Nat) :
    remap k g (remap k f r)=r := by
  by_cases s:head k r<heads k
  · have b := parts k (f (head k r)) (low k r) (Nat.mod_lt _ (Nat.two_pow_pos _))
    simp only [remap, s, ↓reduceIte,b.1,b.2,inside _ s,undo _ s,recovered]
  · simp [remap,s]

def zeroRank (pos x : Nat) := if x=0 then pos else if x≤pos then x-1 else x
def unzero (pos r : Nat) := if r=pos then 0 else if r<pos then r+1 else r
theorem zero_inverse (pos x : Nat) : unzero pos (zeroRank pos x)=x := by
  unfold unzero zeroRank; grind

/-- A finite transportation dual certificate. Checking all symbol/slot pairs
    only uses local inequalities. A competing assignment may permute any
    number of slots. -/
def bill (xs : List (Int × Int)) := (xs.map fun z => z.1*z.2).sum
theorem dual_lower (xs : List (Int × Int)) (u v : Int → Int)
    (feasible : ∀ z ∈ xs, u z.1+v z.2≤z.1*z.2) :
    (xs.map (fun z => u z.1)).sum + (xs.map (fun z => v z.2)).sum ≤ bill xs := by
  induction xs with
  | nil => simp [bill]
  | cons x xs ih =>
    have a:=feasible x (by simp)
    have b:=ih (fun z hz => feasible z (by simp [hz]))
    simp only [List.map_cons,List.sum_cons,bill] at b ⊢
    omega

theorem perm_sum {as bs : List Int} (h : as.Perm bs) : as.sum=bs.sum := by
  induction h with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap => simp only [List.sum_cons];omega
  | trans _ _ a b => exact a.trans b

/-- Equal dual row and column totals are implied by preserving the entire
    frequency and code-length multisets. Tight primal cost reaches the bound. -/
theorem optimal (orig alt : List (Int × Int)) (u v : Int → Int)
    (rows : (alt.map fun z => u z.1).Perm (orig.map fun z => u z.1))
    (cols : (alt.map fun z => v z.2).Perm (orig.map fun z => v z.2))
    (tight : ∀ z ∈ orig, u z.1+v z.2=z.1*z.2)
    (ok : ∀ z ∈ alt, u z.1+v z.2≤z.1*z.2) : bill orig≤bill alt := by
  have h:=dual_lower alt u v ok
  rw [perm_sum rows,perm_sum cols] at h
  suffices eq : bill orig=(orig.map (fun z=>u z.1)).sum+(orig.map (fun z=>v z.2)).sum by omega
  clear rows cols h ok alt
  induction orig with
  | nil => simp [bill]
  | cons x xs ih =>
    have a:=tight x (by simp)
    have b:=ih (fun z hz => tight z (by simp [hz]))
    simp only [bill,List.map_cons,List.sum_cons] at b ⊢
    omega

end TSPred.RiceHead
