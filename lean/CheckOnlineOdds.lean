import TSPred.OnlineOdds
open TSPred
def main (args : List String) : IO Unit := do
  let [tab,states]:=args | throw <| IO.userError "expected certified mantissas and native online experts"
  let some table:=(← IO.FS.readFile tab).splitOn "\n" |>.filter (!·.isEmpty) |>.mapM String.toNat? | throw <| IO.userError "bad exponential table"
  unless table.length==128 && table[0]! == TemporalEvidence.grid do throw <| IO.userError "wrong probability scale"
  let lookup:=fun i=>table[i]!
  let mut count:=0
  for line in (← IO.FS.readFile states).splitOn "\n" do
    if line.isEmpty then continue
    let some row:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "invalid real price"
    let [raw,coarse,fine,e₁,e₂,pool,reference,final] := row.take 8 | throw <| IO.userError "incomplete state"
    let x:=(row.drop 8).take 7
    let y:=row.drop 15
    unless x.length==7 && y.length==7 && raw≥0 && raw<512 && x.head?==some 0 && y.head?==some 0 &&
      coarse==(OnlineOdds.prediction lookup x raw.toNat)/64 && fine==(OnlineOdds.prediction lookup y raw.toNat)/64 &&
      pool==(LastMagnitude.forecast (TemporalEvidence.weight lookup e₁) (64*coarse.toNat+32) (64*fine.toNat+32))/64 &&
      final==(LastMagnitude.forecast (TemporalEvidence.weight lookup e₂) (64*reference.toNat+32) (64*pool.toNat+32))/64 do
      throw <| IO.userError s!"online price at event {count}"
    count:=count+1
  if count==0 then throw <| IO.userError "no mixture events"
  IO.println s!"native_seven_expert_paths={count}"
