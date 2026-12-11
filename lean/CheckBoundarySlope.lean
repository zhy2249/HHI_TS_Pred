import TSPred.BoundarySlope
open TSPred.BoundarySlope
def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected boundary samples"
  let mut count:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some [v,n,k,a,g,p,b,h,q,x,y,z] := (l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad sample"
    let run := fun gain => pairTarget (target a g p gain) (target b h q gain)
    unless 0≤v && k==best v n && x==run 8 && y==run 0 && z==run k.toNat do throw <| IO.userError s!"boundary mismatch {count}"
    count:=count+1
  unless count>0 do throw <| IO.userError "empty boundary samples"
  IO.println s!"native_boundary_pairs={count}"
