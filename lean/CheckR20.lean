import TSPred.IntervalRank
open TSPred.IntervalRank

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected one replay file"
  let lines := (← IO.FS.readFile path).splitOn "\n"
  let mut count := 0
  let mut changed := 0
  for line in lines do
    if line.isEmpty then continue
    let some [l,u,a,r,y] := (line.splitOn " ").mapM String.toNat?
      | throw <| IO.userError s!"bad fields in {line}"
    unless a ≤ 32768 && l ≤ 32768 && u ≤ 32768 && encode 32767 l u a == r &&
           decode 32767 l u r == y && y == a do
      throw <| IO.userError s!"native disagreement in {line}"
    count := count + 1
    if r != a then changed := changed+1
  if count == 0 then throw <| IO.userError "empty replay"
  IO.println s!"checked={count} changed-ranks={changed}"
