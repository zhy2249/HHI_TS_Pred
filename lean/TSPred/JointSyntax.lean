module
public import TSPred.TemporalEvidence
@[expose] public section
namespace TSPred.JointSyntax

/-- The core arithmetic split depends on the nine-bit probability row.
    The normalized interval is the application's pre-renormalization range. -/
def lowWidth (row range : Nat) := range*(min row (511-row))/512+1
def mps (row : Nat) := decide (256≤row)
def base (row range : Nat) := range-lowWidth row range

def emitOffset (row range : Nat) (b : Bool) (offset : Nat) :=
  if b=mps row then offset else base row range+offset

def readOffset (row range z : Nat) := if z<base row range then mps row else !(mps row)
def width (row range : Nat) (b : Bool) :=
  if b=mps row then base row range else lowWidth row range

theorem valid_widths (row range : Nat) (legal : row<512) (normalized : 256≤range) :
  0<lowWidth row range ∧ lowWidth row range<range := by
  have bound : min row (511-row)≤255 := by omega
  have prod:=Nat.mul_le_mul_left range bound
  unfold lowWidth
  omega

theorem read_emitted (row range k : Nat) (b : Bool) (within : k<width row range b) :
   readOffset row range (emitOffset row range b k)=b := by
  by_cases same : b=mps row
  · simp [width,same] at within
    simp [readOffset,emitOffset,same,within]
  · simp [width,same] at within
    have right : ¬base row range+k<base row range := by omega
    cases b <;> cases h : mps row <;> simp_all [readOffset,emitOffset]

/-- Once these arithmetic bins are recovered, either endpoint can update its
    ordinary model and its accumulated temporal evidence with this same bit.
    The offset witness only needs to lie in the transmitted subinterval. -/
theorem update_roundtrip (step : α→Bool→α) (s : α) (row range k : Nat) (b : Bool)
    (inside : k<width row range b) :
    step s (readOffset row range (emitOffset row range b k))=step s b := by
  rw [read_emitted _ _ _ _ inside]

/-- Exact third-order contrast of eight measured bitstreams, including
    sign reordering, arithmetic renormalization, byte escape and SPS. -/
theorem factorial (n a b c ab ac bc abc : Int) :
    abc-n=(a-n)+(b-n)+(c-n)+(ab-a-b+n)+(ac-a-c+n)+(bc-b-c+n)+
             (abc-ab-ac-bc+a+b+c-n) := by omega

def effectiveState (p : Nat) := p/64

theorem split_equivalent (q r range : Nat) (row : effectiveState q=effectiveState r) :
    (q/16384,range*(if q/16384%2=1 then 511-(q/64)%512 else (q/64)%512)/512+1)=
    (r/16384,range*(if r/16384%2=1 then 511-(r/64)%512 else (r/64)%512)/512+1) := by
  unfold effectiveState at row
  have same : q/16384=r/16384 := by omega
  rw [same,row]

end TSPred.JointSyntax
