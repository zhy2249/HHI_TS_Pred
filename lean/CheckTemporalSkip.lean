import TSPred.TemporalSkip
open TSPred.TemporalZero
def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected ternary support counts"
  let mut n:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some row:=(line.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad history"
    let [size,k,s,idx,j,raw,bit] := row | throw <| IO.userError "bad ternary area"
    unless size>0 && k+s≤size && idx==band k size && j==band s size && raw<32768 && bit≤1 do
      throw <| IO.userError "nonmatching history"
    n:=n+1
  if n==0 then throw <| IO.userError "empty ternary history"
  IO.println s!"ternary_reference_areas={n}"
