import TSPred.WithinGroup
open TSPred.R8Minimax.WithinGroup TSPred.R8Minimax.GroupParents

def main : IO Unit := do
  let input ← IO.getStdin
  let mut groups := 0
  let mut positions := 0
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some row := (line.trimAscii.toString.splitOn " ").mapM String.toNat? |
      throw (IO.userError "invalid native field")
    let paid :: bound :: choices :: count :: data := row | throw (IO.userError "incomplete CG")
    if count > 32 || data.length != count * 4 then throw (IO.userError "CG size")
    let entries : List Entry := (List.range count).map fun i =>
      ⟨data[4*i]!, data[4*i+1]!, ⟨data[4*i+2]!,data[4*i+3]!⟩⟩
    if entries.any (fun e => e.rank17 == 0 || e.rank11 == 0 || e.rank17 > 32768 || e.rank11 > 32768 ||
        e.costs.minimax > 2^35 || e.costs.reject > 2^35 ||
        (e.rank17 == e.rank11 && e.costs.minimax != e.costs.reject)) then
      throw (IO.userError "invalid native rank/price")
    let selected := (decisions false entries).zipIdx.foldl (fun n (b,i) => n + b.toNat * 2^i) 0
    if selected != choices || pay advance false entries != paid || reachable false entries != bound ||
        bound > paid then throw (IO.userError "within-CG choice, total or bound")
    groups := groups+1
    positions := positions+count
  if groups == 0 || positions == 0 then throw (IO.userError "empty real capture")
  IO.println s!"PASS groups={groups} regular_nonzeros={positions}"
