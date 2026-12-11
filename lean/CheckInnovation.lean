import TSPred.InnovationGain
open TSPred.InnovationGain TSPred.AmplitudeCentroid
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected real filter and source witnesses"
  let mut n:=0
  for l in (← IO.FS.readFile file).splitOn "\n" do
    if l.isEmpty then continue
    let some [o,b,x,k,lo,hi,rd,y,cost]:=(l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad row"
    unless -16≤k && k≤16 && lo≤x && x≤hi && round16 (k*(x-b))==rd && update lo hi b x k==y && delta o x y==cost do
      throw <| IO.userError s!"native rounded innovation or SSE mismatch in {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "no real innovations"
  IO.println s!"verified_rounded_clipped_innovations={n}"
