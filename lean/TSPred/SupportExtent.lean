module
public import TSPred.GridCalibration
@[expose] public section
namespace TSPred.SupportExtent

def extent (n last : Nat) := n.log2-(last+1).log2
def depth (last position : Nat) := (last+1).log2-(position+1).log2

theorem additive_octaves {n last position : Nat} (valid : last<n) (visited : position≤last) :
    extent n last + depth last position = n.log2-(position+1).log2 := by
  have mono {x y : Nat} (positive : 0 < x) (le : x ≤ y) : x.log2 ≤ y.log2 :=
    (Nat.le_log2 (by omega)).mpr (Nat.le_trans (Nat.log2_self_le (by omega)) le)
  have a:=mono (by omega) (by omega : last+1≤n)
  have b:=mono (by omega) (by omega : position+1≤last+1)
  unfold extent depth;omega

/-- Unconditional independent support paths with last positive at l have one
    forced hit and n-l-1 forced zeros; lower sites are unrestricted. -/
def lastMass (q p n l : Nat) := p*(q-p)^(n-l-1)*q^l

theorem one_more_zero (q low high a b : Nat) (ordered : low≤high) :
    (a*(q-high))*b ≤ a*(b*(q-low)) := by
  have h : q-high≤q-low := by omega
  simpa only [Nat.mul_assoc,Nat.mul_left_comm,Nat.mul_comm] using Nat.mul_le_mul_left (a*b) h

def odds (raw : Nat) (h : Int) :=
  let p:=2*(raw/64)+1
  let num:=p*(256+h).toNat
  let den:=num+(1024-p)*(256-h).toNat
  let next:=min 32767 (max 1 ((32768*num+den/2)/den))
  if next/64=raw/64 then raw else next

theorem neutral {p : Nat} (legal : p<32768) : odds p 0=p := by
  have idx : p/64≤511 := by omega
  unfold odds
  simp only [Int.add_zero,Int.sub_zero]
  change (if min 32767 (max 1 ((32768*((2*(p/64)+1)*256)+
    (((2*(p/64)+1)*256+(1024-(2*(p/64)+1))*256)/2))/
    ((2*(p/64)+1)*256+(1024-(2*(p/64)+1))*256)))/64=p/64 then p else _) = p
  have den : (2*(p/64)+1)*256+(1024-(2*(p/64)+1))*256=262144 := by omega
  simp only [den]
  split <;> omega

theorem same_partition {a b : Nat} (h : a/64=b/64) (d : Int) :
    odds a d/64=odds b d/64 := by
  unfold odds
  simp only [h]
  split <;> omega

end TSPred.SupportExtent
