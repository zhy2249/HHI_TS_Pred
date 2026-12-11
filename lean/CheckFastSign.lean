import TSPred.SupportExtent
def main (args : List String) : IO Unit := do
  let [p]:=args | throw <| IO.userError "expected compiled probability table"
  let mut n:=0
  for l in (← IO.FS.readFile p).splitOn "\n" do
    if l.isEmpty then continue
    let some [h,raw,q]:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad table row"
    unless -255≤h && h≤255 && 0≤raw && raw<32768 && q==TSPred.SupportExtent.odds raw.toNat h do
      throw <| IO.userError s!"compiled sign table mismatch {n}"
    n:=n+1
  unless n>0 && n%512==0 do throw <| IO.userError "incomplete table"
  IO.println s!"formal_odds_rows={n}"
