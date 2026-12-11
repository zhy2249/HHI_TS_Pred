import TSPred.DirectionalInnovation
open TSPred.DirectionalInnovation TSPred.AmplitudeCentroid
def main (args : List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected directional samples"
  let mut n:=0
  for line in (← IO.FS.readFile file).splitOn "\n" do
    if line.isEmpty then continue
    let some [l,x,r,u,d,flag,t,k,lo,hi,o,y,dd]:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad fields"
    unless t==feature l x r u d && (flag==1)==strictExtremum l x r u d && out lo hi x k t==y && delta o x y==dd do
      throw <| IO.userError s!"directional feature, class, clip or SSE disagrees at {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty"
  IO.println s!"native_directional_samples={n}"
