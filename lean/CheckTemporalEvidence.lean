import TSPred.TemporalEvidence
open TSPred
def main (args : List String) : IO Unit := do
  let [table,events] := args | throw <| IO.userError "expected mantissas and actual gates"
  let some items:=(← IO.FS.readFile table).splitOn "\n" |>.filter (!·.isEmpty) |>.mapM String.toNat? | throw <| IO.userError "bad mantissa"
  unless items.length==128 do throw <| IO.userError "wrong evidence table length"
  for (v,i) in items.zipIdx do
    let lo:=(2*v-1)^128
    let value:=(2*TemporalEvidence.grid)^128*2^i
    unless lo≤value && value<(2*v+1)^128 do throw <| IO.userError "uncertified exponent"
  let lookup:=fun i=>items[i]!
  let mut n:=0
  for line in (← IO.FS.readFile events).splitOn "\n" do
    if line.isEmpty then continue
    let some row:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad price state"
    let [s,a,h,q,w,p,c0,c1,t] := row | throw <| IO.userError "short price state"
    unless a≥0 && a<32768 && h≥ -255 && h≤255 && q==SupportExtent.odds a.toNat h &&
      w==TemporalEvidence.weight lookup s && p==LastMagnitude.forecast w.toNat a.toNat q.toNat && t==s+c0-c1 do
      throw <| IO.userError "native price evidence diverged"
    n:=n+1
  if n==0 then throw <| IO.userError "empty real price evidence"
  IO.println s!"certified_mantissas={items.length} native_log_evidence={n}"
