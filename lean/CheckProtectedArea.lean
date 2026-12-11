import TSPred.ProtectedSkip
open TSPred
def main (args : List String) : IO Unit := do
  let [tab,states]:=args | throw <| IO.userError "expected mantissas and direct-protection witnesses"
  let some table:=(← IO.FS.readFile tab).splitOn "\n" |>.filter (!·.isEmpty) |>.mapM String.toNat? | throw <| IO.userError "bad exponent table"
  unless table.length==128 do throw <| IO.userError "incomplete table"
  let lookup:=fun i=>table[i]!
  let mut count:=0
  for line in (← IO.FS.readFile states).splitOn "\n" do
    if line.isEmpty then continue
    let some row:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid integer path"
    let [raw,_,fine,_,outer,pool,reference,final] := row.take 8 | throw <| IO.userError "wrong trial"
    let bank:=row.drop 15
    unless bank.length==7 && bank.head?==some 0 && raw≥0 && raw<512 && fine==pool &&
       fine==(OnlineOdds.prediction lookup bank raw.toNat)/64 &&
       final==ProtectedSkip.predict lookup bank raw.toNat reference.toNat outer do
      throw <| IO.userError "reference and production prediction differ"
    count:=count+1
  if count==0 then throw <| IO.userError "no direct protection witnesses"
  IO.println s!"direct_protection_trials={count}"
