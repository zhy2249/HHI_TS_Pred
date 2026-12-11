import TSPred.EmptySuffix
open TSPred.EmptySuffix
def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected actual zero continuations"
  let mut count:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some (n::used::hit::xs):=(l.splitOn " ").mapM String.toNat? | throw <| IO.userError "bad event"
    unless 0<n && n≤16 && 0<used && used≤n && hit≤1 && (hit==1 || used==n) && xs.length==4*n do throw <| IO.userError "bad path"
    let mut z:=q
    for i in [:n] do
      let j:=n-1-i;let p:=xs[4*j]!
      unless p<q && xs[4*j+2]!<8 do throw <| IO.userError "bad native state"
      z:=zeroStep (midpoint p) z
      unless z==xs[4*j+3]! && adjust p z 0==p do throw <| IO.userError s!"suffix mismatch {count}"
    count:=count+1
  unless count>0 do throw <| IO.userError "empty path set"
  IO.println s!"native_empty_paths={count}"
