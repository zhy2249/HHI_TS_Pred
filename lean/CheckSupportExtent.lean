import TSPred.SupportExtent
open TSPred.SupportExtent
def main (args:List String) : IO Unit := do
  let [file]:=args | throw <| IO.userError "expected support span state"
  let mut n:=0
  for l in (← IO.FS.readFile file).splitOn "\n" do
    if l.isEmpty then continue
    let some [size,last,s,a,b,raw,idx,bit]:=(l.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad span fields"
    unless s≤last && last<size && extent size last==a && depth last s==b && a+b==size.log2-(s+1).log2 &&
      raw<32768 && raw/64==idx && bit<2 do throw <| IO.userError s!"native span disagrees at {n}"
    n:=n+1
  if n==0 then throw <| IO.userError "empty"
  IO.println s!"native_span_witnesses={n}"
