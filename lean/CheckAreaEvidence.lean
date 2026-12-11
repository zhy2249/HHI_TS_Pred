import TSPred.AreaEvidence
open TSPred
def main (args : List String) : IO Unit := do
  let [p] := args | throw <| IO.userError "expected native gate areas"
  let mut n:=0
  for line in (← IO.FS.readFile p).splitOn "\n" do
    if line.isEmpty then continue
    let some row := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "invalid real gate"
    let [size,k,g,b,raw,bit] := row | throw <| IO.userError "bad gate sample"
    unless size>0 && b==AreaEvidence.bucket size && k≤size && (g==5 || g==TemporalZero.band k size) &&
       raw<32768 && bit≤1 do throw <| IO.userError "inconsistent support scale"
    n:=n+1
  if n==0 then throw <| IO.userError "no native area"
  IO.println s!"native_support_areas={n}"
