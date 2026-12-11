import TSPred.JointSyntax
import TSPred.SupportExtent
open TSPred
def main (args : List String) : IO Unit := do
  let [p]:=args | throw <| IO.userError "expected native temporal lookup rows"
  let mut n:=0
  for line in (← IO.FS.readFile p).splitOn "\n" do
    if line.isEmpty then continue
    let some a:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad integer"
    let [h]:=a.take 1 | throw <| IO.userError "no multiplier"
    unless h≥ -255 && h≤255 && a.length==513 do throw <| IO.userError "invalid temporal table"
    for (q,j) in (a.drop 1).zipIdx do
      unless q==(SupportExtent.odds (64*j+32) h)/64 do throw <| IO.userError "joint lookup row differs"
      n:=n+1
  if n==0 then throw <| IO.userError "empty compiled temporal table"
  IO.println s!"native_temporal_probability_rows={n}"
