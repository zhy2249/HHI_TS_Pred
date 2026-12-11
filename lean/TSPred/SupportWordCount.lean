module
public import Std.Tactic.BVDecide
@[expose] public section
namespace TSPred.SupportWordCount

def population (v : BitVec 64) :=
  let a:=v-((v>>>1) &&& 0x5555555555555555)
  let b:=(a &&& 0x3333333333333333)+((a>>>2) &&& 0x3333333333333333)
  let c:=(b+(b>>>4)) &&& 0x0f0f0f0f0f0f0f0f
  (c*0x0101010101010101)>>>56

theorem population_correct (v : BitVec 64) : population v=v.cpop := by
  unfold population
  bv_decide (config := {timeout := 25})

end TSPred.SupportWordCount
