import TSPred.RangeStep
open TSPred.RangeStep

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "range witness required"
  let input ← IO.FS.Handle.mk path .read
  let mut logs : Array Int:=#[]
  let mut upper : Array Int:=#[]
  let mut tables:=0
  let mut extra : Int:=0
  let mut total : Int:=0
  let mut costSum : Int:=0
  let mut changed:=0
  let mut allChanged:=0
  let mut profiles:=0
  let mut last:=-1
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toNat? | throw <| IO.userError "parse"
    match t with
    | [0,x] => logs:=logs.push x
    | [1,m,top] =>
      unless m=upper.size && m<256 do throw <| IO.userError "row"
      upper:=upper.push top
    | [2,v] =>
      unless logs.size=513 && upper.size=256 && tables=0 do throw <| IO.userError "missing table"
      extra:=v
      let phi (r : Nat) := logs[r]!
      for r in [1:513] do
        unless TSPred.ArithmeticCost.potential phi r=phi r do throw <| IO.userError "range potential"
      let mut observed : Int:=0
      for m in [:256] do
        let mut u : Int:=0
        for r in [64:511] do
          let x:=gain phi r m
          unless x≤upper[m]!+(if r<256 then extra else 0) do throw <| IO.userError "bad envelope"
          if r<256 then observed:=max observed (x-upper[m]!)
          else u:=max u x
          tables:=tables+1
        unless u=upper[m]! do throw <| IO.userError "nontight row maximum"
      unless observed=extra do throw <| IO.userError "nontight surcharge"
    | [3,m,n] =>
      unless m<256 && n>0 && last<(m:Int) do throw <| IO.userError "histogram"
      last:=m
      changed:=changed+n
      total:=total+(n:Int)*upper[m]!
    | [4,all,n,s,bound] =>
      unless n=changed && n≤all && s≤all && (bound:Int)=total+(min n s:Int)*extra do
        throw <| IO.userError "window bound"
      profiles:=profiles+1
      total:=0
      allChanged:=allChanged+n
      costSum:=costSum+bound
      changed:=0
      last:= -1
    | _ => throw <| IO.userError "arity"
  unless profiles>0 && changed=0 && tables=114432 do throw <| IO.userError "incomplete"
  IO.println s!"rows={tables} windows={profiles} changed={allChanged} units={costSum}"
