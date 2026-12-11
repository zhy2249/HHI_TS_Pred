module
public import TSPred.NativePartition
@[expose] public section
namespace TSPred.SupportWords

def prefixMask (n : Nat) := 2^n-1
def rangeMask (start stop : Nat) := prefixMask stop ^^^ prefixMask start

theorem mask_bit (start stop i : Nat) (ordered : start≤stop) :
    (rangeMask start stop).testBit i = decide (start≤i ∧ i<stop) := by
  simp only [rangeMask,prefixMask,Nat.testBit_xor,Nat.testBit_two_pow_sub_one]
  by_cases low : i<start
  · have upper : i<stop := by omega
    have before : ¬start≤i := by omega
    simp [low,upper,before]
  · have after : start≤i := by omega
    by_cases upper : i<stop <;> simp [low,upper,after]

theorem union_site (a b c i : Nat) :
    ((a ||| b) ||| c).testBit i=(a.testBit i || b.testBit i || c.testBit i) := by simp [Nat.testBit_or]

theorem masked_site (word start stop i : Nat) (ordered : start≤stop) :
    (word &&& rangeMask start stop).testBit i =
      (word.testBit i && decide (start≤i ∧ i<stop)) := by
  rw [Nat.testBit_and,mask_bit start stop i ordered]

/-- The alternative native gate partition can be installed for just the
    one real bin, avoiding a global gate test on all other regular bins. -/
theorem restored (s : NativePartition.Model) (r : Nat) (b : Bool) :
    {NativePartition.step (NativePartition.setPartition s (64*r+32)) b with weight:=s.weight}
      =NativePartition.step s b := NativePartition.exact_exit ..

end TSPred.SupportWords
