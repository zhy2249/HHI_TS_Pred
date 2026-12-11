import TSPred.AmplitudeCentroid
open TSPred.AmplitudeCentroid
def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected actual source and reconstruction witnesses"
  let mut n:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some [o,x,s,lo,hi,m,p,dm,dp]:=(line.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad sample"
    unless (s==1 || s== -1) && lo≤x && x≤hi && corrected lo hi x s (-1)==m && corrected lo hi x s 1==p &&
      delta o x m==dm && delta o x p==dp do throw <| IO.userError s!"clip/SSE mismatch at {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty"
  IO.println s!"exact_original_reconstructed_samples={n}"
