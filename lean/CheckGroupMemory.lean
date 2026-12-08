import TSPred.GroupParents
open TSPred.R8Minimax.GroupParents

def main : IO Unit := do
  let stream ← IO.getStdin
  let mut tus := 0
  let mut groups := 0
  repeat
    let line ← stream.getLine
    if line.isEmpty then break
    let some fields := (line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw (IO.userError "unsigned values")
    let expected :: ceiling :: count :: values := fields | throw (IO.userError "short row")
    if count == 0 || values.length != 2*count then throw (IO.userError "wrong group count")
    let gs : List Group := (List.range count).map fun i => ⟨values[2*i]!,values[2*i+1]!⟩
    if runPolicy remember false gs != expected || afterFirst false gs != ceiling ||
        oracle gs > ceiling || ceiling > paid false gs then throw (IO.userError "causal price or information bound")
    groups := groups + count
    tus := tus + 1
  if tus == 0 then throw (IO.userError "empty replay")
  IO.println s!"PASS TU={tus} CG={groups}"
