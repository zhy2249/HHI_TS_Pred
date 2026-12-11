module
public import TSPred.NativePartition
public import TSPred.LastMagnitude
@[expose] public section
namespace TSPred.DQHazard

/-- Half-step coordinates. The first positive level is 2-e, the second 4-e.
    The native interpolated dequant is measured separately; this prior starts
    from the nominal geometry only. -/
def first (e : Nat) := 2-e
def second (e : Nat) := 4-e

theorem conditional_interval (e : Nat) (valid : e≤1) :
    (first e + second e) - first e = 4-e := by unfold first second;omega

/-- With half-step geometric survival u, conditional gt1 probabilities are u⁴
    and u³. For k≥2 both cells span two nominal units in either coset. -/
theorem upper_interval (k e : Nat) (large : k≥2) (valid : e≤1) :
    ((2*k-e)+(2*(k+1)-e))-((2*(k-1)-e)+(2*k-e))=4 := by omega

def Q := 32768
def f (r : Nat) := r^3*(Q+r)
def target (raw : Nat) := 2*(64*(raw/64)+32)*Q^3

def search (t : Nat) : Nat → Nat → Nat → Nat
  | 0,lo,_ => lo
  | n+1,lo,hi =>
    let m:=(lo+hi+1)/2
    if f m≤t then search t n m hi else search t n lo (m-1)

def root (raw : Nat) :=
  let t:=target raw
  let r:=search t 16 0 Q
  if r<Q ∧ f (r+1)-t < t-f r then r+1 else r

def predict (raw e : Nat) :=
  let r:=root raw
  let state:=if e%2=0 then (r^4+Q^3/2)/Q^3 else (r^3+Q^2/2)/Q^2
  let cl:=max 1 (min (Q-1) state)
  if cl/64=raw/64 then raw else cl

theorem ordered (a b : Nat) (h : a≤b) : f a≤f b :=
  Nat.mul_le_mul (Nat.pow_le_pow_left h 3) (by omega)

theorem bracket (t : Nat) (n lo hi : Nat) (order : lo≤hi) (lower : f lo≤t) (upper : t<f (hi+1)) :
    let r:=search t n lo hi
    lo≤r ∧ r≤hi ∧ f r≤t ∧ t<f (r+(hi-lo)/2^n+1) := by
  induction n generalizing lo hi with
  | zero => simpa [search,show lo+(hi-lo)=hi by omega] using And.intro order (And.intro lower upper)
  | succ n ih =>
    let m:=(lo+hi+1)/2
    have mid : lo≤m ∧ m≤hi := by dsimp [m];omega
    by_cases test : f m≤t
    · have step : search t (n+1) lo hi = search t n m hi := by
        change (if f m≤t then _ else _)=_
        simp only [test,↓reduceIte]
        rfl
      simp only [step]
      have sub:=ih m hi mid.2 test upper
      have width : hi-m ≤ (hi-lo)/2 := by dsimp [m];omega
      have lens := Nat.div_le_div_right (c:=2^n) width
      rw [Nat.div_div_eq_div_mul] at lens
      rw [Nat.pow_succ];simp only [Nat.mul_comm (2^n) 2]
      exact ⟨by omega,sub.2.1,sub.2.2.1,Nat.lt_of_lt_of_le sub.2.2.2 (ordered _ _ (by omega))⟩
    · have step : search t (n+1) lo hi = search t n lo (m-1) := by
        change (if f m≤t then _ else _)=_
        simp only [test,↓reduceIte]
        rfl
      simp only [step]
      have lm : lo<m := by
        by_cases eq : m=lo
        · exact False.elim (test (eq ▸ lower))
        · omega
      have less := ih lo (m-1) (by omega) lower (by simpa [show m-1+1=m by omega] using Nat.lt_of_not_ge test)
      have width : m-1-lo ≤ (hi-lo)/2 := by dsimp [m];omega
      have lens := Nat.div_le_div_right (c:=2^n) width
      rw [Nat.div_div_eq_div_mul] at lens
      rw [Nat.pow_succ];simp only [Nat.mul_comm (2^n) 2]
      exact ⟨less.1,by omega,less.2.2.1,Nat.lt_of_lt_of_le less.2.2.2 (ordered _ _ (by omega))⟩

end TSPred.DQHazard
