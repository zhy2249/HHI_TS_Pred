import TSPred.Endpoint
open TSPred.Endpoint TSPred.LastMagnitude

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected native endpoint trace"
  let mut n:=0
  for line in (← IO.FS.readFile path).splitOn "\n" do
    if line.isEmpty then continue
    let some [limit,x,k,cat,w,a,c,m,b,post] := (line.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad row"
    unless x≤limit && k<limit && status (decodePrefix (groupPrefix limit x)) k == cat && b<2 &&
      forecast w a c==m && posterior w a c (b==1)==post do
      throw <| IO.userError s!"prefix/mixture divergence at {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty"
  IO.println s!"decoded_prefix_and_probability={n}"
