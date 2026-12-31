import Std

/- E10.1. Exact integer identities for the transport, batch state and active score labels. -/
namespace NonTemporal

def fine (s : Int) := min 96 (max (-96) s)
def feature (s : Int) := min 24 (max (-24) s)
def floorGain (a w z : Int) := (32*a + w*z + 131072) / 262144

theorem fuse (a w z : Int) :
    floorGain a w z = (2*a + (w*z)/16 + 8192)/16384 := by
  unfold floorGain
  omega

theorem after_bias (x : Int) (h₁ : -4190208 ≤ x) (h₂ : x ≤ 4190719)
    (u : Int) (l : -8184 ≤ u) (v : u ≤ 8184) :
    -4190208 ≤ x + u - x/512 ∧ x + u - x/512 ≤ 4190719 := by
  omega

theorem after_scale (x : Int) (h₁ : -6287360 ≤ x) (h₂ : x ≤ 6287871)
    (u : Int) (l : -12280 ≤ u) (v : u ≤ 12280) :
    -6287360 ≤ x + u - x/512 ∧ x + u - x/512 ≤ 6287871 := by
  omega

def e (q y : Int) := 1024*y - 2*q - 1
def dot (q z y : Int) := (z * e q y) / 16
theorem response_delta (q z : Int) :
    dot q z 1 - dot q z 0 = 64*z := by
  unfold dot e
  rw [show 1024 * (1 : Int) - 2*q - 1 = 1024 + (1024 * (0 : Int) - 2*q - 1) by omega]
  rw [Int.mul_add,Int.mul_comm z 1024]
  omega

theorem response_iff (a b x y : Int) :
    ((∀ i : Int, i = 0 ∨ i = 1 → e a i = e b i ∧ dot a x i = dot b y i)) ↔ (a = b ∧ x = y) := by
  constructor
  · intro h
    have h₀ := h 0 (.inl rfl)
    have h₁ := h 1 (.inr rfl)
    have l := response_delta a x
    have r := response_delta b y
    unfold e at h₀ h₁
    omega
  · rintro ⟨rfl,rfl⟩ i _
    exact ⟨rfl,rfl⟩

def ticket (Q : Int → Int) (b w s : Int) :=
  (Q (fine (s+floorGain b w (feature s))),feature s)

theorem order_cut (Q : Int → Int) (mono : ∀ i j, i ≤ j → Q i ≤ Q j)
    (b w x y z : Int) (h₁ : x ≤ y) (h₂ : y ≤ z)
    (same : ticket Q b w x = ticket Q b w z) :
    ticket Q b w y = ticket Q b w x := by
  unfold ticket at *
  have p := congrArg Prod.snd same
  have u := congrArg Prod.fst same
  dsimp only at p u
  have m : feature y = feature x := by unfold feature at *; omega
  rw [m]
  rw [← p] at u
  let d := floorGain b w (feature x)
  have hxy := mono (fine (x+d)) (fine (y+d)) (by unfold fine; omega)
  have hyz := mono (fine (y+d)) (fine (z+d)) (by unfold fine; omega)
  apply Prod.ext
  · dsimp only
    unfold d at hxy hyz
    omega
  · rfl

-- The rounded integer quotient can be tested without computing the quotient.
theorem cut_div (a t b : Nat) (pos : 0 < b) :
    a / b ≤ t ↔ a < (t+1)*b := by
  rw [← Nat.lt_succ_iff, Nat.div_lt_iff_lt_mul pos]

#print axioms fuse
#print axioms after_bias
#print axioms after_scale
#print axioms response_delta
#print axioms response_iff
#print axioms order_cut
#print axioms cut_div
end NonTemporal
