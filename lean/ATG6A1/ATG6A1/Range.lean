module
public import Mathlib.Data.Nat.Basic
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Ring
/-! Width restoration, byte rounding and the divergent common suffix in H2–H4. -/
@[expose] public section
namespace ATG6A1
def widthGood (v : ℕ) : Prop := 64 ≤ v ∧ v ≤ 510
def finishBits (k : ℕ) := 8*((k+9)/8)
def pad (k : ℕ) := finishBits k - (k+2)
theorem pad_range (k : ℕ) : pad k ≤ 7 ∧ k + 2 + pad k = finishBits k := by
  unfold pad finishBits
  omega

theorem byte_saving (k d : ℕ) (h : d ≤ k) :
    finishBits (k-d) + 8*((pad k+d)/8) = finishBits k := by
  unfold pad finishBits
  omega

theorem byte_threshold (k d : ℕ) (h : d ≤ k) :
    finishBits (k-d) < finishBits k ↔ 8 ≤ pad k + d := by
  unfold pad finishBits
  omega

def closeShift (v w : ℕ) :=
  if w ≤ v then 0 else if w ≤ 2*v then 1 else if w ≤ 4*v then 2 else 3

theorem closure (v w : ℕ) (hv : widthGood v) (hw : widthGood w) :
    closeShift v w ≤ 3 ∧ w ≤ 2^(closeShift v w)*v := by
  unfold widthGood at *
  unfold closeShift
  split_ifs <;> norm_num <;> omega

theorem min_closure (v w a : ℕ) (ha : w ≤ 2^a*v) : closeShift v w ≤ a := by
  by_cases h : 3 ≤ a
  · unfold closeShift; split_ifs <;> omega
  · have hc : a = 0 ∨ a = 1 ∨ a = 2 := by omega
    rcases hc with rfl | rfl | rfl <;> norm_num at ha <;> unfold closeShift <;>
      split_ifs <;> omega

theorem closure_iff (v w a : ℕ) (hv : widthGood v) (hw : widthGood w) :
    closeShift v w ≤ a ↔ w ≤ 2^a*v := by
  constructor
  · intro h
    exact (closure v w hv hw).2.trans
      (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by decide) h))
  · exact min_closure v w a

theorem gate (v w k0 k1 d h : ℕ) (hv : widthGood v) (hw : widthGood w) :
    k1 + d + closeShift v w + h ≤ k0 ↔
    k1+d+h ≤ k0 ∧ w ≤ 2^(k0-(k1+d+h))*v := by
  rw [← closure_iff _ _ _ hv hw]
  omega

def rest248 (v : ℕ) : ℕ := v - (v*248/512+1)
def step248 (v : ℕ) : ℕ := if rest248 v < 256 then 2*rest248 v else rest248 v
def idle248 (v : ℕ) : ℕ := if rest248 v < 256 then 0 else 1

theorem trapped : step248 64 = 64 ∧ idle248 64 = 0 := by decide

theorem other_path (v : ℕ) (h : 64 < v) (h' : v ≤ 510) :
    64 < step248 v ∧ step248 v ≤ 510 ∧ v+1 ≤ step248 v +255*idle248 v := by
  unfold step248 idle248 rest248
  split_ifs <;> omega

def after248 (v : ℕ) : ℕ → ℕ
  | 0 => v
  | n+1 => step248 (after248 v n)
def idles (v : ℕ) : ℕ → ℕ
  | 0 => 0
  | n+1 => idles v n + idle248 (after248 v n)

theorem potential (v n : ℕ) (h : 64 < v) (h' : v ≤ 510) :
    64 < after248 v n ∧ after248 v n ≤ 510 ∧
    v+n ≤ after248 v n + 255*idles v n := by
  induction n with
  | zero => simp [after248, idles,h,h']
  | succ n ih =>
    have t := other_path (after248 v n) ih.1 ih.2.1
    rw [after248, idles]
    omega

theorem unbounded (v b : ℕ) (h : 64 < v) (h' : v ≤ 510) :
    b < idles v (255*b+511) := by
  have h1 := potential v (255*b+511) h h'
  omega

def lps3 (v : ℕ) := 64*(v*3/512+1)
theorem split_high (v w : ℕ) (hv : 256 ≤ v) (hv' : v ≤ 341)
    (hw : 342 ≤ w) (hw' : w ≤ 510) :
    lps3 (lps3 v) = 64 ∧ lps3 (lps3 w) = 128 := by
  unfold lps3
  omega

def rot (v : ℕ) := if v ≤ 256 then 2*(v-1) else v-1
theorem enter_pair : rot (rot (rot 64)) = 498 ∧ rot (rot (rot 128)) = 505 := by decide

/-- A trial count realizing a given rotation on [256,510], in zero-based coordinates. -/
def turn (v n : ℕ) := 256+((v-256+255-(n%255))%255)
theorem turn_zero (v : ℕ) (lo : 256 ≤ v) (hi : v ≤ 510) : turn v 0 = v := by
  unfold turn
  omega

theorem turn_step (v n : ℕ) (lo : 256 ≤ v) (hi : v ≤ 510) :
    turn v (n+1) = rot (turn v n) := by
  unfold turn rot
  split_ifs <;> omega

theorem separate (v w : ℕ) (hv : 256 ≤ v) (hv' : v ≤ 510)
    (hw : 256 ≤ w) (hw' : w ≤ 510) (hne : v ≠ w) :
    ∃ n < 255, 256 ≤ turn v n ∧ turn v n ≤ 341 ∧
      342 ≤ turn w n ∧ turn w n ≤ 510 := by
  by_cases h : 342 ≤ turn w (v-256)
  · refine ⟨v-256,?_⟩
    unfold turn at *
    omega
  · refine ⟨(v-256+170)%255,?_⟩
    unfold turn at *
    omega

end ATG6A1
