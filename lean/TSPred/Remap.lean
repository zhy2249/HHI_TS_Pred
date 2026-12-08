module

public import Std

/-! Current 的 TS 系数幅值映射。模型取非负整数，假设 BDPCM 关闭、protect = 0。 -/
@[expose] public section

namespace TSPred

/-- Current 使用两个已知邻居的最大幅值作为预测值。 -/
def currentPredictor (left above : Int) : Nat :=
  max left.natAbs above.natAbs

/-- 对应 CoeffCodingContext::deriveModCoeff，p 是已经选定的预测幅值。 -/
def encodeLevel (p a : Nat) : Nat :=
  if a = 0 then 0
  else if a = p then 1
  else if a < p then a + 1
  else a

/-- 对应 CoeffCodingContext::decDeriveModCoeff。 -/
def decodeLevel (p m : Nat) : Nat :=
  if m = 0 then 0
  else if m = 1 ∧ 0 < p then p
  else if m ≤ p then m - 1
  else m

/-- 编解码两端使用相同预测值时，解码恢复原始幅值。 -/
theorem decode_encode (p a : Nat) : decodeLevel p (encodeLevel p a) = a := by
  unfold decodeLevel encodeLevel
  grind

/-- 每个映射后的幅值都对应一个原始幅值。 -/
theorem encode_decode (p m : Nat) : encodeLevel p (decodeLevel p m) = m := by
  unfold encodeLevel decodeLevel
  grind

end TSPred
