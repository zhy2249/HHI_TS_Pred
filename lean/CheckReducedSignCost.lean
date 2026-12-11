import TSPred.ReducedSignCost
open TSPred
def main (args : List String) : IO Unit := do
  let [file] := args | throw <| IO.userError "expected real native loss minima"
  let mut n:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some all := (line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad sign state"
    let [lo,hi,c,rep,price] := all.take 5 | throw <| IO.userError "short sign state"
    let row:=(all.drop 5).toArray
    unless row.size==16 && lo≥0 && hi≥lo && c==SignMargin.conf lo.toNat hi.toNat &&
       rep==ReducedSignCost.representative (fun i=>row[i]!) c.toNat && row[rep.toNat]! == price do
      throw <| IO.userError "wrong class price from division-free comparison"
    n:=n+1
  if n==0 then throw <| IO.userError "no real signs"
  IO.println s!"native_minimum_price_witnesses={n}"
