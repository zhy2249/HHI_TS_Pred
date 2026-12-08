import TSPred.QuantBudget
open TSPred.R16 TSPred.R16.QuantBudget

def main : IO Unit := do
  let input ← IO.getStdin
  let mut count := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let vals ← (line.trimAscii.toString.splitOn " ").mapM fun s => do
      let some n := s.toNat? | throw (IO.userError s!"invalid integer {s}")
      pure n
    let e :: b :: eo :: bo :: n :: ms := vals | throw (IO.userError "short CG record")
    if ms.length != n || estimateGroup ms e != eo || (groupPlan ms b).2 != bo then
      throw (IO.userError s!"native quantizer or syntax budget differs at CG {count}")
    let exceptional := n > 0 && e == n+6 && ms.dropLast.all (· == 0) && ms.getLast! >= 2
    if e == b && ((eo-3 != bo-3) != exceptional) then
      throw (IO.userError "exceptional shape decision differs")
    count := count+1
  IO.println s!"PASS quantizer groups={count}"
