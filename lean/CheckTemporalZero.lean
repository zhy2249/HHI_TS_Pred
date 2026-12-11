import TSPred.TemporalZero
open TSPred.TemporalZero
def main (args : List String) : IO Unit := do
  let [p] := args | throw <| IO.userError "expected zero-support witnesses"
  let mut n := 0
  for line in (← IO.FS.readFile p).splitOn "\n" do
    if line.isEmpty then continue
    let some row := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid unsigned witness"
    let [x,y,X,Y,k,total,group,raw,shifted,bit,pa,pb,pc,pd] := row | throw <| IO.userError "wrong support vector"
    unless X≥x && Y≥y && total==(X-x)*(Y-y) && k≤total && band k total==group &&
        pa+pb==pc+pd+k && raw<32768 && shifted<32768 && bit≤1 do throw <| IO.userError s!"native zero-support mismatch {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "no support gates"
  IO.println s!"zero_support_witnesses={n}"
