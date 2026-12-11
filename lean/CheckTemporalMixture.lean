import TSPred.TemporalMixture
open TSPred
def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected gate posterior witnesses"
  let mut verified:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some row:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad temporal posterior"
    let [raw,h,q,b,f,g,m,n,F,G] := row | throw <| IO.userError "short gate posterior"
    let flag:=b==1
    unless raw≥0 && raw<32768 && h≥ -255 && h≤255 && (b==0 || b==1) && q==SupportExtent.odds raw.toNat h &&
      TemporalMixture.step f.toNat raw.toNat h flag==(m.toNat,F.toNat) &&
      TemporalMixture.step g.toNat raw.toNat h flag==(n.toNat,G.toNat) do throw <| IO.userError s!"binary mixture differs {verified}"
    verified:=verified+1
  if verified==0 then throw <| IO.userError "empty temporal posterior"
  IO.println s!"native_gate_posteriors={verified}"
