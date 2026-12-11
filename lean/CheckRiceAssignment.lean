import TSPred.RiceHead
open TSPred.RiceHead

def main (args : List String) : IO Unit := do
  let [path] := args | throw <| IO.userError "expected finite Rice dual"
  let mut count:=0
  for l in (← IO.FS.readFile path).splitOn "\n" do
    if l.isEmpty then continue
    let some xs := (l.splitOn " ").mapM String.toInt? | throw <| IO.userError "bad integer"
    let c:=count/48
    let k:=count%8
    let f:=count/8%6
    let n:=heads k
    unless xs.take 3==([c,f,k].map Int.ofNat) && xs.length==8+3*n do throw <| IO.userError "missing domain"
    let v:=(xs.drop 3 |>.take 5).toArray
    let mass:=(xs.drop 8 |>.take n).toArray
    let slots:=(xs.drop (8+n) |>.take n).toArray
    let u:=(xs.drop (8+2*n)).toArray
    unless slots.toList.mergeSort (·≤·) == (List.range n).map Int.ofNat do throw <| IO.userError "not a permutation"
    for i in [:n] do
      let g:=slots[i]!.toNat/2^kept k
      unless mass[i]!≥0 && u[i]!+v[g]! == mass[i]!*(g:Int) do throw <| IO.userError "dual gap"
      for j in [:5] do
        unless u[i]!+v[j]!≤mass[i]!*(j:Int) do throw <| IO.userError "infeasible dual"
      for j in [:i] do
        unless mass[i]! != mass[j]! || u[i]! == u[j]! do throw <| IO.userError "inconsistent row potential"
    count:=count+1
  unless count==96 do throw <| IO.userError "incomplete Rice table"
  IO.println s!"optimal_regularized_assignments={count}"
